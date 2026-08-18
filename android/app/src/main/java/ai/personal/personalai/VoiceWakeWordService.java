package ai.personal.personalai;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.os.Build;
import android.os.IBinder;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.speech.tts.TextToSpeech;
import androidx.core.app.NotificationCompat;

import org.json.JSONObject;
import org.json.JSONException;

import java.io.File;
import java.io.FileReader;
import java.util.Locale;

public class VoiceWakeWordService extends Service implements TextToSpeech.OnInitListener {

    private static final String CHANNEL_ID = "personalai_voice_channel";
    private static final int NOTIF_ID = 101;
    private static final String CONFIG_FILE = "/config/assistant.json";

    private SpeechRecognizer recognizer;
    private boolean isListening = false;
    private TextToSpeech tts;
    private String wakeWord = "hey personal";

    @Override
    public void onCreate() {
        super.onCreate();
        wakeWord = loadWakeWord();
        createNotificationChannel();
        startForeground(NOTIF_ID, buildNotification("Listening for wake word..."));

        tts = new TextToSpeech(this, this);

        recognizer = SpeechRecognizer.createSpeechRecognizer(this);
        recognizer.setRecognitionListener(new RecognitionListener() {
            @Override public void onReadyForSpeech(android.os.Bundle params) {}
            @Override public void onBeginningOfSpeech() {}
            @Override public void onRmsChanged(float rmsdB) {}
            @Override public void onBufferReceived(byte[] buffer) {}
            @Override public void onEndOfSpeech() {
                startListening();
            }
            @Override public void onError(int error) {
                startListening();
            }
            @Override public void onResults(android.os.Bundle results) {
                handleResults(results);
                startListening();
            }
            @Override public void onPartialResults(android.os.Bundle partialResults) {}
            @Override public void onEvent(int eventType, android.os.Bundle params) {}
        });

        startListening();
    }

    private String loadWakeWord() {
        try {
            File file = new File(getFilesDir(), CONFIG_FILE);
            if (!file.exists()) return "hey personal";
            FileReader fr = new FileReader(file);
            char[] buf = new char[(int) file.length()];
            fr.read(buf);
            fr.close();
            String json = new String(buf);
            JSONObject obj = new JSONObject(json);
            String ww = obj.optString("wake_word", null);
            return (ww != null && !ww.isEmpty()) ? ww : "hey personal";
        } catch (Exception e) {
            return "hey personal";
        }
    }

    private void startListening() {
        if (isListening) return;
        isListening = true;
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true);
        intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1);
        try {
            recognizer.startListening(intent);
        } catch (Exception e) {
            isListening = false;
        }
    }

    private void handleResults(android.os.Bundle results) {
        java.util.ArrayList<String> matches = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
        String text = matches != null && !matches.isEmpty() ? matches.get(0) : "";
        if (text == null) text = "";
        String lowered = text.toLowerCase(Locale.getDefault());
        if (lowered.contains(wakeWord)) {
            String query = lowered.replace(wakeWord, "").trim();
            broadcastTranscript(query.isEmpty() ? wakeWord : query);
            return;
        }
        broadcastTranscript(text);
    }

    private void broadcastTranscript(String text) {
        Intent i = new Intent("ai.personal.personalai.TRANSCRIPT");
        i.putExtra("text", text);
        sendBroadcast(i);
    }

    private Notification buildNotification(String content) {
        Intent launch = new Intent(this, MainActivity.class);
        PendingIntent pi = PendingIntent.getActivity(this, 0, launch,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);

        return new NotificationCompat.Builder(this, CHANNEL_ID)
                .setContentTitle("Personal AI")
                .setContentText(content)
                .setSmallIcon(android.R.drawable.ic_dialog_info)
                .setOngoing(true)
                .setContentIntent(pi)
                .build();
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel c = new NotificationChannel(CHANNEL_ID,
                    "Personal AI Voice", NotificationManager.IMPORTANCE_LOW);
            c.setDescription("Wake word and voice assistant");
            NotificationManager n = getSystemService(NotificationManager.class);
            if (n != null) n.createNotificationChannel(c);
        }
    }

    public void speak(String text) {
        if (tts == null) return;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            tts.speak(text, TextToSpeech.QUEUE_ADD, null, "personal-tts");
        } else {
            tts.speak(text, TextToSpeech.QUEUE_ADD, null);
        }
    }

    @Override
    public void onInit(int status) {
        if (status == TextToSpeech.SUCCESS) {
            tts.setLanguage(Locale.getDefault());
        }
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public void onDestroy() {
        if (recognizer != null) {
            recognizer.destroy();
        }
        if (tts != null) {
            tts.stop();
            tts.shutdown();
        }
        super.onDestroy();
    }
}
