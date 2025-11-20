/**
 * Background Emotion Tracking System
 * Automatically detects user emotion every 20 seconds across all pages
 * No popup - runs silently in background and sends data to backend
 */

class BackgroundEmotionTracker {
    constructor() {
        this.video = null;
        this.stream = null;
        this.canvas = null;
        this.context = null;
        this.trackingInterval = null;
        this.isInitialized = false;
        this.emotionHistory = [];
        this.sessionId = this.generateSessionId();
        
        // Configuration
        this.DETECTION_INTERVAL = 20000; // 20 seconds
        this.RETRY_DELAY = 5000; // 5 seconds if camera fails
    }

    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    async initialize() {
        if (this.isInitialized) return true;

        try {
            // Create hidden video element for camera feed
            this.video = document.createElement('video');
            this.video.style.display = 'none';
            this.video.autoplay = true;
            this.video.playsInline = true;
            document.body.appendChild(this.video);

            // Create hidden canvas for frame capture
            this.canvas = document.createElement('canvas');
            this.canvas.style.display = 'none';
            this.canvas.width = 640;
            this.canvas.height = 480;
            document.body.appendChild(this.canvas);
            this.context = this.canvas.getContext('2d');

            // Request camera access
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: { width: 640, height: 480 }
            });
            this.video.srcObject = this.stream;

            // Wait for video to be ready
            await new Promise((resolve) => {
                this.video.onloadedmetadata = () => {
                    this.video.play();
                    resolve();
                };
            });

            this.isInitialized = true;
            console.log('✓ Background emotion tracker initialized');
            return true;

        } catch (error) {
            console.error('Failed to initialize emotion tracker:', error);
            this.isInitialized = false;
            return false;
        }
    }

    async captureFrame() {
        if (!this.isInitialized || !this.video || !this.canvas) {
            return null;
        }

        try {
            // Draw current video frame to canvas
            this.context.drawImage(this.video, 0, 0, this.canvas.width, this.canvas.height);
            
            // Show face detection canvas (like GitHub repo style)
            this.drawFaceDetectionBox();
            
            // Convert canvas to base64 image
            const imageData = this.canvas.toDataURL('image/jpeg', 0.8);
            return imageData;

        } catch (error) {
            console.error('Error capturing frame:', error);
            return null;
        }
    }

    drawFaceDetectionBox() {
        // Create/show face detection canvas overlay
        let faceCanvas = document.getElementById('faceDetectionCanvas');
        if (!faceCanvas) {
            faceCanvas = document.createElement('canvas');
            faceCanvas.id = 'faceDetectionCanvas';
            faceCanvas.style.cssText = 'position: fixed; top: 20px; right: 20px; width: 320px; height: 240px; border: 2px solid #FF6B35; border-radius: 10px; z-index: 10000; background: rgba(0,0,0,0.8);';
            document.body.appendChild(faceCanvas);
        }
        
        faceCanvas.width = 320;
        faceCanvas.height = 240;
        faceCanvas.style.display = 'block';
        
        const ctx = faceCanvas.getContext('2d');
        
        // Draw video frame
        ctx.drawImage(this.video, 0, 0, 320, 240);
        
        // Draw face detection box (center area)
        ctx.strokeStyle = '#00FF00';
        ctx.lineWidth = 3;
        ctx.strokeRect(80, 40, 160, 160);
        
        // Draw corner markers
        this.drawCorner(ctx, 80, 40, 20, 20);
        this.drawCorner(ctx, 240, 40, -20, 20);
        this.drawCorner(ctx, 80, 200, 20, -20);
        this.drawCorner(ctx, 240, 200, -20, -20);
        
        // Add "Detecting..." text
        ctx.fillStyle = '#00FF00';
        ctx.font = '14px Arial';
        ctx.fillText('🎥 Detecting emotion...', 10, 220);
        
        // Hide after 2 seconds
        setTimeout(() => {
            if (faceCanvas) faceCanvas.style.display = 'none';
        }, 2000);
    }

    drawCorner(ctx, x, y, w, h) {
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x + w, y);
        ctx.moveTo(x, y);
        ctx.lineTo(x, y + h);
        ctx.stroke();
    }

    async detectEmotion() {
        // Skip detection if game modal is active
        const gameModal = document.getElementById('gameModal');
        if (gameModal && gameModal.classList.contains('active')) {
            console.log('Game is active, skipping emotion detection');
            return null;
        }
        
        const frame = await this.captureFrame();
        if (!frame) {
            console.warn('No frame captured, skipping detection');
            return null;
        }

        try {
            // Send frame to backend for emotion detection
            const response = await fetch('/api/emotion/detect', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    image: frame,
                    sessionId: this.sessionId,
                    timestamp: new Date().toISOString(),
                    page: window.location.pathname
                })
            });

            if (!response.ok) {
                throw new Error(`Detection failed: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.success && data.emotion) {
                console.log('Emotion detected:', data.emotion, 'Confidence:', data.confidence);
                
                // Store in history
                this.emotionHistory.push({
                    emotion: data.emotion,
                    confidence: data.confidence,
                    timestamp: new Date().toISOString(),
                    page: window.location.pathname
                });

                // Keep only last 50 detections
                if (this.emotionHistory.length > 50) {
                    this.emotionHistory.shift();
                }

                // Send to analytics/storage endpoint
                this.saveEmotionData(data);

                return data;
            }

            return null;

        } catch (error) {
            console.error('Error detecting emotion:', error);
            return null;
        }
    }

    async saveEmotionData(emotionData) {
        try {
            // Save emotion data for visualization and analytics
            await fetch('/api/emotion/track', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    sessionId: this.sessionId,
                    emotion: emotionData.emotion,
                    confidence: emotionData.confidence,
                    timestamp: new Date().toISOString(),
                    page: window.location.pathname,
                    userAgent: navigator.userAgent
                })
            });
        } catch (error) {
            console.error('Error saving emotion data:', error);
        }
    }

    async start() {
        // Initialize camera if not already done
        const initialized = await this.initialize();
        if (!initialized) {
            console.warn('Camera initialization failed, will retry...');
            // Retry after delay
            setTimeout(() => this.start(), this.RETRY_DELAY);
            return;
        }

        // Start periodic detection
        if (this.trackingInterval) {
            clearInterval(this.trackingInterval);
        }

        console.log('🎥 Starting background emotion tracking (every 20 seconds)...');

        // Detect immediately on start
        this.detectEmotion();

        // Then detect every 20 seconds
        this.trackingInterval = setInterval(() => {
            this.detectEmotion();
        }, this.DETECTION_INTERVAL);
    }

    stop() {
        console.log('Stopping background emotion tracking...');

        // Stop interval
        if (this.trackingInterval) {
            clearInterval(this.trackingInterval);
            this.trackingInterval = null;
        }

        // Stop camera stream
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }

        // Remove elements
        if (this.video) {
            this.video.remove();
            this.video = null;
        }

        if (this.canvas) {
            this.canvas.remove();
            this.canvas = null;
        }

        this.isInitialized = false;
    }

    getEmotionHistory() {
        return this.emotionHistory;
    }

    getStartEmotion() {
        return this.emotionHistory.length > 0 ? this.emotionHistory[0] : null;
    }

    getCurrentEmotion() {
        return this.emotionHistory.length > 0 
            ? this.emotionHistory[this.emotionHistory.length - 1] 
            : null;
    }

    getEmotionSummary() {
        if (this.emotionHistory.length === 0) return null;

        // Calculate emotion distribution
        const emotionCounts = {};
        this.emotionHistory.forEach(entry => {
            emotionCounts[entry.emotion] = (emotionCounts[entry.emotion] || 0) + 1;
        });

        // Get most common emotion
        const mostCommon = Object.entries(emotionCounts)
            .sort((a, b) => b[1] - a[1])[0];

        return {
            startEmotion: this.getStartEmotion(),
            currentEmotion: this.getCurrentEmotion(),
            mostCommonEmotion: mostCommon ? mostCommon[0] : null,
            totalDetections: this.emotionHistory.length,
            emotionDistribution: emotionCounts,
            sessionId: this.sessionId
        };
    }
}

// Global instance
window.emotionTracker = new BackgroundEmotionTracker();

// Auto-start when page loads (with small delay to ensure camera permission)
window.addEventListener('DOMContentLoaded', () => {
    // Delay start to avoid blocking page load
    setTimeout(() => {
        window.emotionTracker.start();
    }, 2000);
});

// Stop tracking when page unloads
window.addEventListener('beforeunload', () => {
    window.emotionTracker.stop();
});

// Handle visibility changes (pause when tab hidden, resume when visible)
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        console.log('Tab hidden - pausing emotion tracking');
        if (window.emotionTracker.trackingInterval) {
            clearInterval(window.emotionTracker.trackingInterval);
        }
    } else {
        console.log('Tab visible - resuming emotion tracking');
        window.emotionTracker.start();
    }
});
