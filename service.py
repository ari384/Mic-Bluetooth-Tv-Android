import time
from jnius import autoclass

# Memuat kelas native Android
PythonService = autoclass('org.kivy.android.PythonService')
Context = autoclass('android.content.Context')
AudioManager = autoclass('android.media.AudioManager')
AudioRecord = autoclass('android.media.AudioRecord')
AudioTrack = autoclass('android.media.AudioTrack')
AudioFormat = autoclass('android.media.AudioFormat')
MediaRecorderAudioSource = autoclass('android.media.MediaRecorder$AudioSource')

def start_karaoke_loop():
    service = PythonService.mService
    service.setAutoRestartService(True)

    # 1. Aktifkan jalur mikrofon Bluetooth (Bluetooth SCO)
    audio_manager = service.getSystemService(Context.AUDIO_SERVICE)
    audio_manager.setMode(AudioManager.MODE_IN_COMMUNICATION)
    audio_manager.startBluetoothSco()
    audio_manager.setBluetoothScoOn(True)

    # 2. Konfigurasi frekuensi & buffer audio (latensi rendah)
    sample_rate = 16000 # Standar optimal untuk Bluetooth SCO
    channel_in = AudioFormat.CHANNEL_IN_MONO
    channel_out = AudioFormat.CHANNEL_OUT_MONO
    encoding = AudioFormat.ENCODING_PCM_16BIT

    min_buf_in = AudioRecord.getMinBufferSize(sample_rate, channel_in, encoding)
    min_buf_out = AudioTrack.getMinBufferSize(sample_rate, channel_out, encoding)
    buffer_size = max(min_buf_in, min_buf_out)

    # 3. Inisialisasi perekam (mikrofon) & pemutar (speaker/soundbar)
    recorder = AudioRecord(
        MediaRecorderAudioSource.VOICE_COMMUNICATION,
        sample_rate, channel_in, encoding, buffer_size
    )

    player = AudioTrack(
        AudioManager.STREAM_MUSIC,
        sample_rate, channel_out, encoding, buffer_size,
        AudioTrack.MODE_STREAM
    )

    recorder.startRecording()
    player.play()

    # Buffer array byte
    audio_data = bytearray(buffer_size)

    try:
        while True:
            # Baca suara dari mic Bluetooth dan langsung keluarkan ke TV/Soundbar
            bytes_read = recorder.read(audio_data, 0, buffer_size)
            if bytes_read > 0:
                player.write(audio_data, 0, bytes_read)
    except Exception as e:
        print("Error audio loop:", e)
    finally:
        recorder.stop()
        recorder.release()
        player.stop()
        player.release()
        audio_manager.stopBluetoothSco()
        audio_manager.setBluetoothScoOn(False)
        audio_manager.setMode(AudioManager.MODE_NORMAL)

if __name__ == '__main__':
    start_karaoke_loop()
