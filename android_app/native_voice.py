import threading

try:
    from jnius import autoclass, PythonJavaClass, java_method
    from android.permissions import request_permissions, Permission
    NATIVE_AVAILABLE = True
except Exception:
    NATIVE_AVAILABLE = False

class NativeVoice:
    def __init__(self, on_result, on_error=None):
        self.on_result = on_result
        self.on_error = on_error or (lambda msg: None)
        self.activity = None
        self.recognizer = None
        self.tts = None
        self.listener = None
        self.tts_listener = None
        self.ready = False
        self.pending_speech = None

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

            # Keep TTS initialization independent from speech-recognition
            # availability so spoken replies still work if no recognizer service
            # is installed on the device.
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

                @java_method('()V')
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
                                owner.on_error("Tamil TTS language is unavailable on this device.")
                            owner.ready = True
                            if owner.pending_speech:
                                pending = owner.pending_speech
                                owner.pending_speech = None
                                owner.speak(pending)
                        else:
                            owner.on_error("Android TextToSpeech initialization failed.")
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
            self.pending_speech = str(message)
            return
        try:
            self.tts.speak(
                str(message),
                self.TextToSpeech.QUEUE_FLUSH,
                None
            )
        except Exception as exc:
            self.on_error(str(exc))

    def stop(self):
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
