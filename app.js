/**
 * KathaChitra - Cultural Storytelling Platform
 * Frontend Application Logic
 * 
 * Handles UI interactions and API communication
 */

// ============================================================================
// Configuration
// ============================================================================

const CONFIG = {
    API_BASE_URL: 'http://localhost:8000',
    ENDPOINTS: {
        health: '/health',
        generate: '/generate',
        generateVideo: '/generate-video'
    }
};

// ============================================================================
// DOM Elements
// ============================================================================

const elements = {
    // Form elements
    form: document.getElementById('story-form'),
    cultureSelect: document.getElementById('culture-select'),
    languageSelect: document.getElementById('language-select'),
    themeSelect: document.getElementById('theme-select'),
    outputTextualCheckbox: document.getElementById('output-textual'),
    outputVideoCheckbox: document.getElementById('output-video'),
    checkboxError: document.getElementById('checkbox-error'),
    generateBtn: document.getElementById('generate-btn'),

    // Video options
    videoOptions: document.getElementById('video-options'),
    enableCaptions: document.getElementById('enable-captions'),
    captionStatus: document.getElementById('caption-status'),

    // Sections
    configSection: document.getElementById('config-section'),
    loadingSection: document.getElementById('loading-section'),
    resultsSection: document.getElementById('results-section'),
    errorSection: document.getElementById('error-section'),

    // Loading elements
    loadingTitle: document.getElementById('loading-title'),
    loadingMessage: document.getElementById('loading-message'),
    stepStory: document.getElementById('step-story'),
    stepImage: document.getElementById('step-image'),
    stepAudio: document.getElementById('step-audio'),
    stepVideo: document.getElementById('step-video'),

    // Results elements
    storyTitle: document.getElementById('story-title'),
    cultureValue: document.getElementById('culture-value'),
    languageValue: document.getElementById('language-value'),
    storyImageContainer: document.getElementById('story-image-container'),
    storyImage: document.getElementById('story-image'),
    storyContent: document.getElementById('story-content'),
    storyText: document.getElementById('story-text'),
    storyMoral: document.getElementById('story-moral'),
    videoContainer: document.getElementById('video-container'),
    storyVideo: document.getElementById('story-video'),
    downloadVideo: document.getElementById('download-video'),
    toggleCaptionsBtn: document.getElementById('toggle-captions-btn'),
    captionStatusText: document.getElementById('caption-status-text'),

    // Action buttons
    newStoryBtn: document.getElementById('new-story-btn'),
    retryBtn: document.getElementById('retry-btn')
};

// ============================================================================
// Application State
// ============================================================================

let state = {
    isGenerating: false,
    currentStory: null,
    wantTextual: true,
    wantVideo: false,
    enableCaptions: false,
    voiceStyle: 'storyteller',  // Default voice style
    videoImageBase64: null  // Store video background separately
};

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

async function initializeApp() {
    // Check API health
    const health = await checkHealth();
    if (health) {
        console.log('API connected:', health.status);
    }

    // Event listeners
    elements.form.addEventListener('submit', handleGenerate);
    elements.newStoryBtn.addEventListener('click', resetToConfig);
    elements.retryBtn.addEventListener('click', resetToConfig);

    // Checkbox change handlers
    elements.outputTextualCheckbox.addEventListener('change', updateOutputState);
    elements.outputVideoCheckbox.addEventListener('change', updateOutputState);

    // Caption toggle handler (config section)
    if (elements.enableCaptions) {
        elements.enableCaptions.addEventListener('change', () => {
            state.enableCaptions = elements.enableCaptions.checked;
            if (elements.captionStatus) {
                elements.captionStatus.textContent = state.enableCaptions ? 'On' : 'Off';
            }
        });
    }

    // Voice selection handler
    const voiceSelect = document.getElementById('voice-select');
    if (voiceSelect) {
        voiceSelect.addEventListener('change', () => {
            state.voiceStyle = voiceSelect.value;
        });
    }

    // Caption toggle button (video player section)
    if (elements.toggleCaptionsBtn) {
        elements.toggleCaptionsBtn.addEventListener('click', toggleVideoCaptions);
    }

    // Initialize state
    updateOutputState();
}

function updateOutputState() {
    state.wantTextual = elements.outputTextualCheckbox.checked;
    state.wantVideo = elements.outputVideoCheckbox.checked;

    // Show/hide video options based on video checkbox
    if (elements.videoOptions) {
        elements.videoOptions.hidden = !state.wantVideo;
    }

    // Hide error when user changes selection
    if (elements.checkboxError) {
        elements.checkboxError.hidden = true;
    }
}

// ============================================================================
// API Functions
// ============================================================================

async function apiRequest(endpoint, options = {}) {
    const url = `${CONFIG.API_BASE_URL}${endpoint}`;

    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json'
        }
    };

    const response = await fetch(url, { ...defaultOptions, ...options });

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `API Error: ${response.status}`);
    }

    return response;
}

async function checkHealth() {
    try {
        const response = await apiRequest(CONFIG.ENDPOINTS.health);
        return await response.json();
    } catch (error) {
        console.error('Health check failed:', error);
        return null;
    }
}

async function generateContent(culture, language, theme, wantTextual, wantVideo) {
    const response = await apiRequest(CONFIG.ENDPOINTS.generate, {
        method: 'POST',
        body: JSON.stringify({
            culture,
            language,
            theme,
            generate_textual: wantTextual,
            generate_video: wantVideo
        })
    });

    return await response.json();
}

async function generateVideo(title, culture, language, storyText, videoImage, enableCaptions, voiceStyle) {
    const response = await apiRequest(CONFIG.ENDPOINTS.generateVideo, {
        method: 'POST',
        body: JSON.stringify({
            title,
            culture,
            language,
            story_text: storyText,
            video_image: videoImage,
            enable_captions: enableCaptions,
            voice_style: voiceStyle || 'storyteller'
        })
    });

    // Return blob for video with explicit type
    const blob = await response.blob();
    return new Blob([blob], { type: 'video/mp4' });
}

// ============================================================================
// Main Generation Handler
// ============================================================================

async function handleGenerate(event) {
    event.preventDefault();

    if (state.isGenerating) return;

    // Get form values
    const culture = elements.cultureSelect.value;
    const language = elements.languageSelect.value;
    const theme = elements.themeSelect.value;

    // Validate checkbox selection
    if (!state.wantTextual && !state.wantVideo) {
        if (elements.checkboxError) {
            elements.checkboxError.hidden = false;
        }
        return;
    }

    // Validate form
    if (!culture || !language || !theme) {
        showError('Please select culture, language, and genre');
        return;
    }

    state.isGenerating = true;
    updateButtonState(true);
    showSection('loading');

    // Configure loading steps visibility
    if (elements.stepAudio) elements.stepAudio.hidden = !state.wantVideo;
    if (elements.stepVideo) elements.stepVideo.hidden = !state.wantVideo;

    try {
        // Step 1: Generate story and images
        updateLoadingStep('story', 'active');
        updateLoadingMessage('Crafting Your Story', 'Weaving cultural narratives...');

        const storyData = await generateContent(
            culture, language, theme,
            state.wantTextual, state.wantVideo
        );

        state.currentStory = storyData;
        state.videoImageBase64 = storyData.video_image;  // Store for video generation

        updateLoadingStep('story', 'complete');
        updateLoadingStep('image', 'complete');

        // Step 2: Generate video if requested
        if (state.wantVideo) {
            updateLoadingStep('audio', 'active');
            updateLoadingMessage('Creating Video', 'Generating narration...');

            const videoBlob = await generateVideo(
                storyData.title,
                culture,
                language,
                storyData.story_text,
                state.videoImageBase64,
                state.enableCaptions,
                state.voiceStyle
            );

            updateLoadingStep('audio', 'complete');
            updateLoadingStep('video', 'complete');

            // Create video URL
            const videoUrl = URL.createObjectURL(videoBlob);
            state.currentStory.videoUrl = videoUrl;
        }

        // Display results
        displayResults(storyData, state.wantTextual, state.wantVideo);
        showSection('results');

    } catch (error) {
        console.error('Generation failed:', error);
        showError(error.message || 'Generation failed. Please try again.');
    } finally {
        state.isGenerating = false;
        updateButtonState(false);
    }
}

// ============================================================================
// UI Update Functions
// ============================================================================

function showSection(sectionName) {
    elements.configSection.hidden = sectionName !== 'config';
    elements.loadingSection.hidden = sectionName !== 'loading';
    elements.resultsSection.hidden = sectionName !== 'results';
    elements.errorSection.hidden = sectionName !== 'error';
}

function updateLoadingStep(step, status) {
    const stepElement = elements[`step${step.charAt(0).toUpperCase() + step.slice(1)}`];
    if (stepElement) {
        stepElement.classList.remove('active', 'complete');
        if (status) {
            stepElement.classList.add(status);
        }
    }
}

function updateLoadingMessage(title, message) {
    if (elements.loadingTitle) elements.loadingTitle.textContent = title;
    if (elements.loadingMessage) elements.loadingMessage.textContent = message;
}

function updateButtonState(isLoading) {
    const btnText = elements.generateBtn.querySelector('.btn-text');
    const btnLoading = elements.generateBtn.querySelector('.btn-loading');

    if (btnText) btnText.hidden = isLoading;
    if (btnLoading) btnLoading.hidden = !isLoading;
    elements.generateBtn.disabled = isLoading;
}

function displayResults(data, showTextual, showVideo) {
    // Title and meta
    elements.storyTitle.textContent = data.title;
    if (elements.cultureValue) elements.cultureValue.textContent = data.culture;
    if (elements.languageValue) elements.languageValue.textContent = data.language;

    // Display order: Image → Text → Video

    // Story image (use story_image for display)
    if (data.story_image) {
        elements.storyImage.src = `data:image/png;base64,${data.story_image}`;
        elements.storyImageContainer.hidden = false;
    } else {
        elements.storyImageContainer.hidden = true;
    }

    // Story text - ALWAYS show when story_text is available (regardless of showTextual flag)
    if (data.story_text) {
        elements.storyText.textContent = data.story_text;
        elements.storyContent.hidden = false;

        // Moral
        if (data.moral) {
            const moralText = elements.storyMoral.querySelector('.moral-text');
            if (moralText) moralText.textContent = data.moral;
            elements.storyMoral.hidden = false;
        } else {
            elements.storyMoral.hidden = true;
        }
    } else {
        elements.storyContent.hidden = true;
    }

    // Video
    if (showVideo && data.videoUrl) {
        elements.storyVideo.src = data.videoUrl;

        // Create a safe filename for download
        const safeTitle = data.title
            .replace(/[^a-zA-Z0-9\s]/g, '')  // Remove special chars
            .replace(/\s+/g, '_')            // Replace spaces with underscores
            .substring(0, 50) || 'KathaChitra_Story';    // Limit length, fallback name
        const filename = `${safeTitle}_video.mp4`;

        // Store video URL and filename in state for download handler
        state.videoDownloadInfo = {
            url: data.videoUrl,
            filename: filename
        };

        // Set up click handler using File API for reliable filename
        elements.downloadVideo.onclick = async (e) => {
            e.preventDefault();

            const info = state.videoDownloadInfo;
            if (!info || !info.url) {
                alert('Video not ready. Please wait for generation to complete.');
                return;
            }

            try {
                // Show downloading state
                const originalHTML = elements.downloadVideo.innerHTML;
                elements.downloadVideo.innerHTML = '<span>⏳</span> Downloading...';
                elements.downloadVideo.style.pointerEvents = 'none';

                // Fetch the blob from the blob URL
                const response = await fetch(info.url);
                const blobData = await response.blob();

                // Create a File object (more reliable for filename than Blob)
                const file = new File([blobData], info.filename, { type: 'video/mp4' });
                const downloadUrl = URL.createObjectURL(file);

                // Create anchor with download attribute
                const anchor = document.createElement('a');
                anchor.href = downloadUrl;
                anchor.download = info.filename;
                anchor.style.cssText = 'position:fixed;left:-9999px;top:-9999px';
                document.body.appendChild(anchor);

                // Trigger download after brief delay
                await new Promise(resolve => setTimeout(resolve, 100));
                anchor.click();

                // Cleanup after download starts
                setTimeout(() => {
                    document.body.removeChild(anchor);
                    URL.revokeObjectURL(downloadUrl);
                    elements.downloadVideo.innerHTML = originalHTML;
                    elements.downloadVideo.style.pointerEvents = '';
                }, 1000);

            } catch (error) {
                console.error('Download failed:', error);
                elements.downloadVideo.innerHTML = '<span>⬇</span> Download Video';
                elements.downloadVideo.style.pointerEvents = '';
                alert('Download failed. Right-click the video and select "Save video as..." to download manually.');
            }
        };

        elements.videoContainer.hidden = false;
    } else {
        elements.videoContainer.hidden = true;
    }
}


function showError(message) {
    const errorMsg = document.getElementById('error-message');
    if (errorMsg) errorMsg.textContent = message;
    showSection('error');
}

function resetToConfig() {
    // Reset state
    state.currentStory = null;
    state.videoImageBase64 = null;

    // Reset loading steps
    ['story', 'image', 'audio', 'video'].forEach(step => {
        updateLoadingStep(step, null);
    });

    // Revoke video URL if exists
    if (elements.storyVideo.src && elements.storyVideo.src.startsWith('blob:')) {
        URL.revokeObjectURL(elements.storyVideo.src);
    }

    showSection('config');
}

// ============================================================================
// Utility Functions
// ============================================================================

function formatDate(date) {
    return new Intl.DateTimeFormat('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(date);
}

// Toggle video captions on/off during playback
function toggleVideoCaptions() {
    const video = elements.storyVideo;
    const statusText = elements.captionStatusText;

    if (video && video.textTracks && video.textTracks.length > 0) {
        // Toggle the first text track
        const track = video.textTracks[0];
        if (track.mode === 'showing') {
            track.mode = 'hidden';
            if (statusText) statusText.textContent = 'Off';
            if (elements.toggleCaptionsBtn) elements.toggleCaptionsBtn.classList.remove('active');
        } else {
            track.mode = 'showing';
            if (statusText) statusText.textContent = 'On';
            if (elements.toggleCaptionsBtn) elements.toggleCaptionsBtn.classList.add('active');
        }
    } else {
        // No tracks - toggle visual state to indicate captions were/weren't generated
        if (elements.toggleCaptionsBtn) {
            const isActive = elements.toggleCaptionsBtn.classList.toggle('active');
            if (statusText) statusText.textContent = isActive ? 'On' : 'Off';
        }
    }
}
