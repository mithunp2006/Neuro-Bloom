// NeuroBloom - Exit Summary Modal
// Shows user their session summary when they attempt to leave

(function() {
    'use strict';

    // Track message count
    window.neuroBloomMessageCount = 0;

    // Create exit summary modal HTML
    const modalHTML = `
        <div id="exitSummaryModal" style="display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.9); z-index: 10000; animation: fadeIn 0.3s ease-out;">
            <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); background: white; border-radius: 20px; padding: 2rem; max-width: 600px; width: 90%; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);">
                <div style="text-align: center; margin-bottom: 1.5rem;">
                    <div style="width: 80px; height: 80px; background: linear-gradient(135deg, #26a69a, #00897b); border-radius: 50%; margin: 0 auto 1rem; display: flex; align-items: center; justify-content: center; font-size: 2.5rem;">
                        🌿
                    </div>
                    <h2 style="color: #00897b; margin-bottom: 0.5rem; font-size: 1.8rem;">Your Wellness Journey</h2>
                    <p style="color: #546e7a;">Thank you for taking time for your mental health</p>
                </div>

                <div id="summaryContent" style="background: #e0f2f1; padding: 1.5rem; border-radius: 15px; margin-bottom: 1.5rem;">
                    <div style="text-align: center; padding: 2rem;">
                        <div style="width: 40px; height: 40px; border: 4px solid #26a69a; border-top-color: transparent; border-radius: 50%; margin: 0 auto; animation: spin 1s linear infinite;"></div>
                        <p style="margin-top: 1rem; color: #546e7a;">Generating your session summary...</p>
                    </div>
                </div>

                <div style="display: flex; gap: 1rem;">
                    <button id="exitStayBtn" style="flex: 1; padding: 1rem; background: linear-gradient(135deg, #26a69a, #00897b); color: white; border: none; border-radius: 12px; font-size: 1rem; font-weight: 600; cursor: pointer; transition: transform 0.2s;">
                        Continue Journey
                    </button>
                    <button id="exitLeaveBtn" style="flex: 1; padding: 1rem; background: #e0e0e0; color: #424242; border: none; border-radius: 12px; font-size: 1rem; font-weight: 600; cursor: pointer; transition: transform 0.2s;">
                        Leave Site
                    </button>
                </div>
            </div>
        </div>

        <style>
            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
            }

            @keyframes spin {
                from { transform: rotate(0deg); }
                to { transform: rotate(360deg); }
            }

            #exitStayBtn:hover, #exitLeaveBtn:hover {
                transform: scale(1.05);
            }

            #exitStayBtn:active, #exitLeaveBtn:active {
                transform: scale(0.95);
            }
        </style>
    `;

    // Add modal to page when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initExitSummary);
    } else {
        initExitSummary();
    }

    function initExitSummary() {
        // Add modal HTML
        document.body.insertAdjacentHTML('beforeend', modalHTML);

        // Get modal elements
        const modal = document.getElementById('exitSummaryModal');
        const summaryContent = document.getElementById('summaryContent');
        const stayBtn = document.getElementById('exitStayBtn');
        const leaveBtn = document.getElementById('exitLeaveBtn');

        let leavingPage = false;
        let summaryShown = false;

        // Exit summary disabled - was triggering on tab switches causing irritation
        // Only show if user explicitly clicks exit button in navbar
        window.showExitSummaryManual = function() {
            if (!summaryShown) {
                showExitSummary();
            }
        };

        // Stay button
        stayBtn.addEventListener('click', () => {
            modal.style.display = 'none';
            summaryShown = false;
        });

        // Leave button
        leaveBtn.addEventListener('click', () => {
            leavingPage = true;
            window.close();
            // If window.close() doesn't work, redirect to home
            setTimeout(() => {
                window.location.href = '/';
            }, 100);
        });

        async function showExitSummary() {
            summaryShown = true;
            modal.style.display = 'block';

            try {
                // Gather session data from sessionStorage
                const sessionData = {
                    session_start: sessionStorage.getItem('session_start') || new Date().toISOString(),
                    chat_duration: parseInt(sessionStorage.getItem('chat_duration') || '0'),
                    message_count: parseInt(sessionStorage.getItem('message_count') || '0'),
                    visited_vr_therapy: sessionStorage.getItem('visited_vr_therapy') || 'false',
                    vr_experience: sessionStorage.getItem('vr_experience') || '',
                    vr_duration: parseInt(sessionStorage.getItem('vr_duration') || '0')
                };

                // Build query string
                const params = new URLSearchParams(sessionData);

                // Fetch summary
                const response = await fetch(`/api/session/summary?${params}`);
                const data = await response.json();

                if (data.status === 'success') {
                    displaySummary(data);
                } else {
                    throw new Error('Failed to load summary');
                }
            } catch (error) {
                console.error('Error loading summary:', error);
                summaryContent.innerHTML = `
                    <p style="color: #e74c3c; text-align: center;">Could not load session summary</p>
                    <p style="color: #546e7a; text-align: center; margin-top: 0.5rem;">Thank you for visiting NeuroBloom!</p>
                `;
            }
        }

        function displaySummary(data) {
            const { session, chatbot, vr_therapy, insights } = data;

            let html = '<div style="color: #424242;">';

            // Session duration
            html += `
                <div style="margin-bottom: 1rem; text-align: center;">
                    <div style="font-size: 2rem; color: #26a69a; font-weight: bold;">${session.duration_formatted}</div>
                    <div style="color: #546e7a;">Time spent on wellness</div>
                </div>
            `;

            // Statistics grid
            html += '<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin: 1.5rem 0;">';

            // Chat stats
            if (chatbot.messages > 0) {
                html += `
                    <div style="background: white; padding: 1rem; border-radius: 10px; text-align: center;">
                        <div style="font-size: 1.5rem; color: #26a69a; font-weight: bold;">${chatbot.messages}</div>
                        <div style="color: #546e7a; font-size: 0.9rem;">Messages exchanged</div>
                    </div>
                `;
            }

            // VR stats
            if (vr_therapy.visited) {
                html += `
                    <div style="background: white; padding: 1rem; border-radius: 10px; text-align: center;">
                        <div style="font-size: 1.5rem; color: #26a69a; font-weight: bold;">VR</div>
                        <div style="color: #546e7a; font-size: 0.9rem;">Therapy explored</div>
                    </div>
                `;
            }

            html += '</div>';

            // Topics discussed
            if (chatbot.topics && chatbot.topics.length > 0) {
                html += '<div style="margin: 1rem 0;">';
                html += '<div style="font-weight: 600; color: #00897b; margin-bottom: 0.5rem;">Topics Discussed:</div>';
                html += '<div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">';
                chatbot.topics.forEach(topic => {
                    html += `<span style="background: white; padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.9rem; color: #546e7a;">${topic}</span>`;
                });
                html += '</div>';
                html += '</div>';
            }

            // VR experience
            if (vr_therapy.visited && vr_therapy.experience) {
                html += `
                    <div style="margin: 1rem 0;">
                        <div style="font-weight: 600; color: #00897b; margin-bottom: 0.5rem;">VR Experience:</div>
                        <div style="background: white; padding: 0.75rem; border-radius: 10px; color: #546e7a;">${vr_therapy.experience}</div>
                    </div>
                `;
            }

            // Insights
            if (insights && insights.length > 0) {
                html += '<div style="margin-top: 1.5rem; padding-top: 1rem; border-top: 2px solid #b2dfdb;">';
                html += '<div style="font-weight: 600; color: #00897b; margin-bottom: 0.5rem;">🌟 Your Journey:</div>';
                insights.forEach(insight => {
                    html += `<div style="color: #546e7a; margin-bottom: 0.3rem;">• ${insight}</div>`;
                });
                html += '</div>';
            }

            html += '</div>';

            summaryContent.innerHTML = html;
        }
    }
})();
