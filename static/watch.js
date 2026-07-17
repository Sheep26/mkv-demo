var video = document.getElementById('video');
var videoSrc = `/api/view_media`;

if (Hls.isSupported()) {
    const hls = new Hls();
    hls.loadSource(videoSrc);
    hls.attachMedia(video);
} else if (video.canPlayType('application/vnd.apple.mpegurl')) {
    // Fallback for native Safari support
    video.src = videoSrc;
}