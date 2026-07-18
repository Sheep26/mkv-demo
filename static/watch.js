var video = document.getElementById('video');
var videoSrc = `/api/view_media`;

const hls = new Hls();

// Check video valid.
const checkInterval = setInterval(async () => {
    const req = await fetch(videoSrc);

    if (req.status == 200) {
        console.log("Loading media.");
        loadMedia();

        clearInterval(checkInterval);
    }
}, 1000);

function setToStart() {
    video.currentTime = 0;

    hls.off(Hls.Events.BUFFER_APPENDED, setToStart);
}

function loadMedia() {
    hls.on(Hls.Events.BUFFER_APPENDED, setToStart);

    hls.loadSource(videoSrc);
    hls.attachMedia(video);
}