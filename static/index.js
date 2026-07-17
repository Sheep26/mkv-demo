const media_div = document.getElementById('media');

async function get_media() {
    const req = await fetch('/api/get_media');
    
    return await req.json();
}

get_media().then(function(media) {
    // We have got our media, we should add it to the page.

    for (let index in media) {
        media_div.innerHTML += `
            <a href="/watch?media=${index}">${media}</a>
        `;
    }
});