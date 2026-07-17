var video = document.getElementById('video');
var videoSrc = `/api/view_media`;

const hls = new Hls();

hls.loadSource(videoSrc);
hls.attachMedia(video);

// 2. Handle errors and force a hard source reload if native retries fail
hls.on(Hls.Events.ERROR, function (event, data) {
    if (data.fatal) {
        switch (data.type) {
            case Hls.ErrorTypes.NETWORK_ERROR:
                console.log('Fatal network error encountered, attempting to reload source...');

                // Clear resources and forcefully re-load the stream source
                setTimeout(() => {
                    hls.loadSource(videoSrc);
                    hls.startLoad();
                }, 1000);
                break;

            case Hls.ErrorTypes.MEDIA_ERROR:
                console.log('Fatal media error encountered, trying to recover...');

                setTimeout(hls.recoverMediaError, 1000);
                break;

            default:
                console.error('Unrecoverable fatal error:', data.details);

                hls.destroy();
                break;
        }
    }
});