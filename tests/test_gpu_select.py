"""GPU choice for the PyTorch models: the emptiest GPU, matched by UUID, and the
CPU when a model would not fit. torch and nvidia-smi are both faked, so this runs
on any machine (CI included)."""

import sys
import types

import pytest

from ai_detect import backends

GPU0 = "71dff8d0-5306-4d80-94cb-888dc861168e"
GPU1 = "1daedd89-1bc7-cbbb-030b-0bc640b34de3"


def _fake_torch(monkeypatch, uuids, available=True):
    cuda = types.SimpleNamespace(
        is_available=lambda: available,
        device_count=lambda: len(uuids),
        get_device_properties=lambda i: types.SimpleNamespace(uuid=uuids[i]),
        mem_get_info=lambda i: pytest.fail("mem_get_info creates a CUDA context; must not be called"),
    )
    torch = types.SimpleNamespace(cuda=cuda, device=lambda s: s)
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.delenv("AI_DETECT_DEVICE", raising=False)
    return torch


def _free(monkeypatch, mapping):
    monkeypatch.setattr(backends, "_gpu_free_mb", lambda: mapping)


def test_picks_the_gpu_with_most_free_memory_not_the_first(monkeypatch):
    _fake_torch(monkeypatch, [GPU0, GPU1])
    _free(monkeypatch, {GPU0: 2578, GPU1: 16717})  # the first card is the full one
    assert backends.resolve_torch_device("auto", need_mb=1736) == "cuda:1"


def test_matches_by_uuid_not_by_position(monkeypatch):
    # torch's order differs from nvidia-smi's (or CUDA_VISIBLE_DEVICES remapped it)
    _fake_torch(monkeypatch, [GPU1, GPU0])
    _free(monkeypatch, {GPU0: 16717, GPU1: 2578})
    assert backends.resolve_torch_device("auto", need_mb=1736) == "cuda:1"


def test_cpu_when_the_model_fits_on_no_gpu(monkeypatch):
    _fake_torch(monkeypatch, [GPU0, GPU1])
    _free(monkeypatch, {GPU0: 2000, GPU1: 1500})  # need 1736 + 1024 headroom
    assert backends.resolve_torch_device("auto", need_mb=1736) == "cpu"


def test_explicit_cuda_still_tries_the_emptiest_gpu(monkeypatch):
    _fake_torch(monkeypatch, [GPU0, GPU1])
    _free(monkeypatch, {GPU0: 2000, GPU1: 1500})
    assert backends.resolve_torch_device("cuda", need_mb=1736) == "cuda:0"


def test_small_model_fits_where_a_large_one_does_not(monkeypatch):
    _fake_torch(monkeypatch, [GPU0])
    _free(monkeypatch, {GPU0: 2000})
    assert backends.resolve_torch_device("auto", need_mb=598) == "cuda:0"   # tabularis
    assert backends.resolve_torch_device("auto", need_mb=1736) == "cpu"     # desklib


def test_no_nvidia_smi_falls_back_to_the_first_device(monkeypatch):
    _fake_torch(monkeypatch, [GPU0, GPU1])
    _free(monkeypatch, {})
    assert backends.resolve_torch_device("auto", need_mb=1736) == "cuda"


def test_cpu_preference_and_no_cuda(monkeypatch):
    _fake_torch(monkeypatch, [GPU0])
    _free(monkeypatch, {GPU0: 40000})
    assert backends.resolve_torch_device("cpu", need_mb=1736) == "cpu"
    _fake_torch(monkeypatch, [], available=False)
    assert backends.resolve_torch_device("auto", need_mb=1736) == "cpu"


def test_env_var_cpu_is_honoured(monkeypatch):
    _fake_torch(monkeypatch, [GPU0])
    _free(monkeypatch, {GPU0: 40000})
    monkeypatch.setenv("AI_DETECT_DEVICE", "cpu")
    assert backends.resolve_torch_device(None, need_mb=1736) == "cpu"


def test_nvidia_smi_output_parsing(monkeypatch):
    out = (f"GPU-{GPU0.upper()}, 16717\n"
           f"GPU-{GPU1}, 2578\n"
           "garbage line\n"
           "GPU-xyz, [N/A]\n")
    monkeypatch.setattr(backends.subprocess, "run",
                        lambda *a, **k: types.SimpleNamespace(returncode=0, stdout=out))
    assert backends._gpu_free_mb() == {GPU0: 16717, GPU1: 2578}


def test_nvidia_smi_missing(monkeypatch):
    def boom(*a, **k):
        raise FileNotFoundError("nvidia-smi")
    monkeypatch.setattr(backends.subprocess, "run", boom)
    assert backends._gpu_free_mb() == {}
