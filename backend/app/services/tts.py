import io


class TTSError(Exception):
    pass


def synthesize(text: str, lang: str = "en", slow: bool = False) -> bytes:
    try:
        from gtts import gTTS
        from gtts.tts import gTTSError
    except ImportError as e:
        raise TTSError("gTTS is not installed (pip install gTTS)") from e
    buf = io.BytesIO()
    try:
        gTTS(text=text, lang=lang, slow=slow, timeout=8).write_to_fp(buf)
    except (gTTSError, ValueError, AssertionError) as e:
        raise TTSError(f"gTTS failed (it needs internet access to Google): {e}") from e
    except Exception as e:  # network errors surface as requests exceptions
        raise TTSError(f"gTTS failed (it needs internet access to Google): {e}") from e
    return buf.getvalue()
