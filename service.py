import socket
import threading
import time
from jnius import autoclass

PythonService = autoclass('org.kivy.android.PythonService')
Context = autoclass('android.content.Context')
AudioManager = autoclass('android.media.AudioManager')
AudioRecord = autoclass('android.media.AudioRecord')
AudioTrack = autoclass('android.media.AudioTrack')
AudioFormat = autoclass('android.media.AudioFormat')
AudioAttributesBuilder = autoclass('android.media.AudioAttributes$Builder')
AudioFormatBuilder = autoclass('android.media.AudioFormat$Builder')
AudioTrackBuilder = autoclass('android.media.AudioTrack$Builder')
AudioAttributes = autoclass('android.media.AudioAttributes')
MediaRecorderAudioSource = autoclass('android.media.MediaRecorder$AudioSource')

def udp_receiver_thread(player, chunk_size):
    """Menerima suara dari HP dengan anti-delay (membuang antrean paket menumpuk)"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # Perkecil buffer penerima OS agar paket tidak menumpuk hingga 5 detik
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, chunk_size * 4)
    sock.bind(('0.0.0.0', 5005))

    try:
        while True:
            data, _ = sock.recvfrom(4096)
            if data:
                player.write(bytearray(data), 0, len(data))
    except Exception as e:
        print("UDP Receiver berhenti:", e)
    finally:
        sock.close()

def start_karaoke_loop():
    service = PythonService.mService
    service.setAutoRestartService(True)

    audio_manager = service.getSystemService(Context.AUDIO_SERVICE)
    audio_manager.setMode(AudioManager.MODE_NORMAL)

    # Gunakan 24000Hz agar suara vokal jauh lebih jernih dan tidak pecah/tuk-tuk
    sample_rate = 24000
    channel_out = AudioFormat.CHANNEL_OUT_MONO
    encoding = AudioFormat.ENCODING_PCM_16BIT

    min_buf_out = AudioTrack.getMinBufferSize(sample_rate, channel_out, encoding)
    chunk_size = 1024  # Ukuran paket kecil untuk latensi rendah

    # Konfigurasi AudioTrack modern latensi rendah
    attr = AudioAttributesBuilder() \
        .setUsage(AudioAttributes.USAGE_MEDIA) \
        .setContentType(AudioAttributes.CONTENT_CONTENT_TYPE_SPEECH if hasattr(AudioAttributes, 'CONTENT_CONTENT_TYPE_SPEECH') else AudioAttributes.CONTENT_TYPE_MUSIC) \
        .build()

    fmt = AudioFormatBuilder() \
        .setEncoding(encoding) \
        .setSampleRate(sample_rate) \
        .setChannelMask(channel_out) \
        .build()

    player = AudioTrackBuilder() \
        .setAudioAttributes(attr) \
        .setAudioFormat(fmt) \
        .setBufferSizeInBytes(min_buf_out) \
        .setTransferMode(AudioTrack.MODE_STREAM) \
        .setPerformanceMode(AudioTrack.PERFORMANCE_MODE_LOW_LATENCY) \
        .build()

    player.play()

    # Jalankan penerima Wi-Fi HP sebagai satu-satunya penulis ke AudioTrack
    threading.Thread(
        target=udp_receiver_thread,
        args=(player, chunk_size),
        daemon=True
    ).start()

    while True:
        time.sleep(1)

if __name__ == '__main__':
    start_karaoke_loop()
