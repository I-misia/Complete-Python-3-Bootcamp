document.addEventListener('DOMContentLoaded', function() {
    const whiteNoiseBtn = document.getElementById('white-noise-btn');
    const audioPlayer = document.getElementById('audio-player');

    whiteNoiseBtn.addEventListener('click', function() {
        audioPlayer.src = '/static/audio/white_noise.wav';
        audioPlayer.play();
    });
});
