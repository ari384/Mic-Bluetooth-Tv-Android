import socket
import threading
import time
from jnius import autoclass

PythonService = autoclass('org.kivy.android.PythonService')
Context = autoclass('android.content.Context')
AudioManager = autoclass('android.media.AudioManager')
AudioTrack = autoclass('android.media.AudioTrack')
AudioFormat = autoclass('android.media.AudioFormat')
AudioAttributesBuilder = autoclass('android.media.AudioAttributes$Builder')
AudioFormatBuilder = autoclass('android.media.AudioFormat$Builder')
AudioTrackBuilder = autoclass('android.media.AudioTrack$Builder')
AudioAttributes = autoclass('android.media.AudioAttributes')
PowerManager = autoclass('android.os.PowerManager')
NotificationBuilder = autoclass('android.app.Notification$Builder')
NotificationChannel = autoclass('android.app.NotificationChannel')
NotificationManager = autoclass('android.app.NotificationManager')
BuildVersion = autoclass('android.os.Build$VERSION')

def keep_service_alive(service):
    """Mengubah service menjadi Foreground Service resmi + WakeLock agar tidak dimatikan TV"""
    channel_id = "karaoke_bg_channel"
    if BuildVersion.SDK_INT >= 26:
        channel = NotificationChannel(
            channel_id,
            "Karaoke Background Service",
            NotificationManager.IMPORTANCE_LOW
        )
        notif_manager = service.getSystemService(Context.NOTIFICATION_SERVICE)
        notif_manager.createNotificationChannel(channel)
        builder = NotificationBuilder(service, channel_id)
    else:
        builder = NotificationBuilder(service)

    icon_id = service.getApplicationInfo().icon
    notification = builder \
        .setContentTitle("Mic Karaoke TV Aktif") \
        .setContentText("Menerima suara mikrofon di latar belakang...") \
        .setSmallIcon(icon_id) \
        .setOngoing(True) \
        .build()

    # Angka 1 adalah ID notifikasi foreground
    service.startForeground(1, notification)

    # Kunci CPU agar tidak masuk mode tidur saat YouTube berjalan
    power_manager = service.getSystemService(Context.POWER_SERVICE)
    wake_lock = power_manager.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "KaraokeTV::MicWakeLock")
    wake_lock.acquire()
    return wake_lock

def udp_receiver_thread(player, chunk_size):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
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
    wake_lock = keep_service_alive(service)

    audio_manager = service.getSystemService(Context.AUDIO_SERVICE)
    audio_manager.setMode(AudioManager.MODE_NORMAL)

    sample_rate = 44100
    channel_out = AudioFormat.CHANNEL_OUT_MONO
    encoding = AudioFormat.ENCODING_PCM_16BIT

    min_buf_out = AudioTrack.getMinBufferSize(sample_rate, channel_out, encoding)
    chunk_size = 2048

    attr = AudioAttributesBuilder() \
        .setUsage(AudioAttributes.USAGE_MEDIA) \
        .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC) \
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

    threading.Thread(
        target=udp_receiver_thread,
        args=(player, chunk_size),
        daemon=True
    ).start()

    try:
        while True:
            time.sleep(1)
    finally:
        if wake_lock.isHeld():
            wake_lock.release()

if __name__ == '__main__':
    start_karaoke_loop()
