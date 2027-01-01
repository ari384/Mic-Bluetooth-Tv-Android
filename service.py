import socket
import threading
from jnius import autoclass

PythonService = autoclass('org.kivy.android.PythonService')
Context = autoclass('android.content.Context')
AudioManager = autoclass('android.media.AudioManager')
AudioRecord = autoclass('android.media.AudioRecord')
AudioTrack = autoclass('android.media.AudioTrack')
AudioFormat = autoclass('android.media.AudioFormat')
MediaRecorderAudioSource = autoclass('android.media.MediaRecorder$AudioSource')

def udp_receiver_thread(player, buffer_size):
    """Menerima suara dari HP via Wi-Fi (UDP Port 5005)"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('0.0.0.0', 5005))

    try:
        while True:
            data, _ = sock.recvfrom(buffer_size * 2)
            if data:
                player.write(bytearray(data), 0, len(data))
    except Exception as e:
        print("UDP Receiver berhenti:", e)
    finally:
        sock.close()

def bluetooth_mic_thread(audio_manager, player, sample_rate, channel_in, encoding, buffer_size):
    """Menangkap suara dari mikrofon Bluetooth jika tersambung (terpisah agar tidak mengganggu Wi-Fi)"""
    try:
        audio_manager.startBluetoothSco()
        audio_manager.setBluetoothScoOn(True)

        recorder = AudioRecord(
            MediaRecorderAudioSource.MIC,
            sample_rate, channel_in, encoding, buffer_size
        )
        recorder.startRecording()
        audio_data = bytearray(buffer_size)

        while True:
            bytes_read = recorder.read(audio_data, 0, buffer_size)
            if bytes_read > 0:
                player.write(audio_data, 0, bytes_read)
    except Exception as e:
        print("Bluetooth mic standby/error:", e)

def start_karaoke_loop():
    service = PythonService.mService
    service.setAutoRestartService(True)

    audio_manager = service.getSystemService(Context.AUDIO_SERVICE)
    # Biarkan mode tetap NORMAL agar output suara selalu keluar ke TV / Soundbar
    audio_manager.setMode(AudioManager.MODE_NORMAL)

    sample_rate = 16000
    channel_in = AudioFormat.CHANNEL_IN_MONO
    channel_out = AudioFormat.CHANNEL_OUT_MONO
    encoding = AudioFormat.ENCODING_PCM_16BIT

    min_buf_in = AudioRecord.getMinBufferSize(sample_rate, channel_in, encoding)
    min_buf_out = AudioTrack.getMinBufferSize(sample_rate, channel_out, encoding)
    buffer_size = max(min_buf_in, min_buf_out)

    player = AudioTrack(
        AudioManager.STREAM_MUSIC,
        sample_rate, channel_out, encoding, buffer_size,
        AudioTrack.MODE_STREAM
    )
    player.play()

    # Jalankan penerima Wi-Fi HP & mikrofon Bluetooth secara paralel
    threading.Thread(
        target=udp_receiver_thread,
        args=(player, buffer_size),
        daemon=True
    ).start()

    threading.Thread(
        target=bluetooth_mic_thread,
        args=(audio_manager, player, sample_rate, channel_in, encoding, buffer_size),
        daemon=True
    ).start()

    # Jaga service tetap hidup di latar belakang
    import time
    while True:
        time.sleep(1)

if __name__ == '__main__':
    start_karaoke_loop()
