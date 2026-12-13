import threading

try:
    from jnius import autoclass, PythonJavaClass, java_method
    from android.permissions import request_permissions, Permission
    NATIVE_AVAILABLE = True
except Exception:
    NATIVE_AVAILABLE = False

class NativeVoice:
    def __init__(self, on_result, on_error=None, on_ready=None, on_speech_done=None):
        self.on_result = on_result
        self.on_error = on_error or (lambda msg: None)
        self.on_ready = on_ready or (lambda: None)
        self.on_speech_done = on_speech_done or (lambda: None)
        self._speech_timer = None
        self._utterance_id = 0
        self.activity = None
        self.recognizer = None
        self.tts = None
        self.listener = None
        self.tts_listener = None
        self.ready = False

        if not NATIVE_AVAILABLE:
            return

        try:
            PythonActivity = autoclass(
                'org.kivy.android.PythonActivity'
            )
            self.activity = PythonActivity.mActivity

            self.permission_granted = False
            self.permission_pending = True

            def permission_callback(permissions, grants):
                self.permission_granted = (
                    bool(grants) and all(bool(g) for g in grants)
                )
                self.permission_pending = False
                if not self.permission_granted:
                    self.on_error("Microphone permission denied.")
                else:
                    self._initialize_voice()

            request_permissions(
                [Permission.RECORD_AUDIO],
                permission_callback
            )

        except Exception as exc:
            self.on_error("Native voice init: " + str(exc))
            self.ready = False


    def _initialize_voice(self):
        try:
            SpeechRecognizer = autoclass(
                'android.speech.SpeechRecognizer'
            )
            self.SpeechRecognizer = SpeechRecognizer
            self.Intent = autoclass('android.content.Intent')
            self.RecognizerIntent = autoclass(
                'android.speech.RecognizerIntent'
            )
            self.Locale = autoclass('java.util.Locale')
            self.TextToSpeech = autoclass(
                'android.speech.tts.TextToSpeech'
            )

            if not SpeechRecognizer.isRecognitionAvailable(
                self.activity
            ):
                raise RuntimeError(
                    "Android speech recognition unavailable"
                )

            self.recognizer = SpeechRecognizer.createSpeechRecognizer(
                self.activity
            )

            owner = self

            class Listener(PythonJavaClass):
                __javainterfaces__ = [
                    'android/speech/RecognitionListener'
                ]
                __javacontext__ = 'app'

                @java_method('(Landroid/os/Bundle;)V')
                def onReadyForSpeech(self, params):
                    pass

                @java_method('()V')
                def onBeginningOfSpeech(self):
                    pass

                @java_method('(F)V')
                def onRmsChanged(self, value):
                    pass

                @java_method('([B)V')
                def onBufferReceived(self, buffer):
                    pass

                @java_method('()V')
                def onEndOfSpeech(self):
                    pass

                @java_method('(I)V')
                def onError(self, error):
                    owner.on_error(
                        "Speech recognition error: " + str(error)
                    )

                @java_method('(Landroid/os/Bundle;)V')
                def onResults(self, bundle):
                    try:
                        values = bundle.getStringArrayList(
                            owner.RecognizerIntent.RESULTS_RECOGNITION
                        )
                        if values and values.size() > 0:
                            owner.on_result(str(values.get(0)))
                        else:
                            owner.on_error("குரல் கிடைக்கவில்லை.")
                    except Exception as exc:
                        owner.on_error(str(exc))

                @java_method('(Landroid/os/Bundle;)V')
                def onPartialResults(self, bundle):
                    pass

                @java_method('(ILandroid/os/Bundle;)V')
                def onEvent(self, event, bundle):
                    pass

            self.listener = Listener()
            self.recognizer.setRecognitionListener(self.listener)

            class TTSListener(PythonJavaClass):
                __javainterfaces__ = [
                    'android/speech/tts/TextToSpeech$OnInitListener'
                ]
                __javacontext__ = 'app'

                @java_method('(I)V')
                def onInit(self, status):
                    try:
                        if status == 0:
                            language_status = owner.tts.setLanguage(
                                owner.Locale.forLanguageTag("ta-IN")
                            )
                            if language_status < 0:
                                raise RuntimeError(
                                    "Tamil TextToSpeech language data is unavailable"
                                )
                            owner.ready = True
                            owner.on_ready()
                        else:
                            owner.on_error(
                                "Android TextToSpeech initialization failed: " + str(status)
                            )
                    except Exception as exc:
                        owner.on_error(str(exc))

            self.tts_listener = TTSListener()
            self.tts = self.TextToSpeech(
                self.activity,
                self.tts_listener
            )

        except Exception as exc:
            self.on_error("Native voice init: " + str(exc))
            self.ready = False

    def listen(self):
        if getattr(self, "permission_pending", False):
            self.on_error("Microphone permission request is pending.")
            return
        if not getattr(self, "permission_granted", False):
            self.on_error("Microphone permission is not granted.")
            return
        if not NATIVE_AVAILABLE or self.recognizer is None:
            self.on_error("Native speech recognizer unavailable.")
            return

        try:
            intent = self.Intent(
                self.RecognizerIntent.ACTION_RECOGNIZE_SPEECH
            )
            intent.putExtra(
                self.RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                self.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM
            )
            intent.putExtra(
                self.RecognizerIntent.EXTRA_LANGUAGE,
                "ta-IN"
            )
            intent.putExtra(
                self.RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE,
                "ta-IN"
            )
            intent.putExtra(
                self.RecognizerIntent.EXTRA_MAX_RESULTS,
                1
            )
            self.recognizer.startListening(intent)
        except Exception as exc:
            self.on_error(str(exc))

    def speak(self, message):
        if self.tts is None or not self.ready:
            self.on_error("Tamil TextToSpeech not ready.")
            return
        try:
            if self._speech_timer is not None:
                self._speech_timer.cancel()
            self._utterance_id += 1
            text = str(message)
            self.tts.speak(
                text,
                self.TextToSpeech.QUEUE_FLUSH,
                None,
                "jarvis_{}".format(self._utterance_id)
            )
            # Android TTS exposes completion through an abstract Java class,
            # which Pyjnius cannot safely implement as a Python interface.
            # Use a conservative duration estimate and cancel it on Stop/new speech.
            delay = max(2.0, min(240.0, len(text) / 8.0 + 1.5))
            self._speech_timer = threading.Timer(
                delay, self.on_speech_done
            )
            self._speech_timer.daemon = True
            self._speech_timer.start()
        except Exception as exc:
            self.on_error(str(exc))

    def stop(self):
        if self._speech_timer is not None:
            self._speech_timer.cancel()
            self._speech_timer = None
        try:
            if self.recognizer is not None:
                self.recognizer.stopListening()
        except Exception:
            pass

        try:
            if self.tts is not None:
                self.tts.stop()
        except Exception:
            pass

    def close(self):
        self.stop()
        try:
            if self.recognizer is not None:
                self.recognizer.destroy()
        except Exception:
            pass
        try:
            if self.tts is not None:
                self.tts.shutdown()
        except Exception:
            pass
