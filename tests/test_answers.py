import subprocess
from avatars.answers import answer, FALLBACK, LlamaCppAdapter


class Fake:
    def __init__(self, result):
        self.result = result
    def generate(self, question, context, timeout):
        assert timeout > 0
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


def test_fake_success():
    assert answer('q', 'c', Fake(' yes ')) == 'yes'


def test_empty():
    assert answer('q', 'c', Fake(' ')) == FALLBACK


def test_timeout():
    assert answer('q', 'c', Fake(TimeoutError())) == FALLBACK


def test_missing(tmp_path):
    assert answer('q', 'c', LlamaCppAdapter(tmp_path / 'missing')) == FALLBACK


def test_default_missing_model_falls_back(monkeypatch):
    monkeypatch.delenv('LOCAL_MODEL_GGUF', raising=False)
    monkeypatch.delenv('LLAMA_CLI', raising=False)
    assert answer('q', 'c') == FALLBACK


def test_process_arguments(tmp_path, monkeypatch):
    model = tmp_path / 'model.gguf'
    model.touch()
    def run(args, **kwargs):
        assert args[args.index('-ngl') + 1] == '0'
        assert kwargs['timeout'] == 2
        assert not kwargs.get('shell', False)
        return subprocess.CompletedProcess(args, 0, stdout='answer')
    monkeypatch.setattr(subprocess, 'run', run)
    assert answer('q', 'c', LlamaCppAdapter(model), timeout=2) == 'answer'


def test_process_failure(tmp_path, monkeypatch):
    model = tmp_path / 'model.gguf'
    model.touch()
    def run(*args, **kwargs):
        raise subprocess.TimeoutExpired('llama-cli', 1)
    monkeypatch.setattr(subprocess, 'run', run)
    assert answer('q', 'c', LlamaCppAdapter(model), timeout=1) == FALLBACK
