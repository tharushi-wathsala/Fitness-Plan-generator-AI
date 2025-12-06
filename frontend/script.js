// --- AUTH & SESSION LOGIC ---
const AUTH_KEY = 'fitnessUser';
const API_BASE_URL = 'http://localhost:5000/api';

// Authentication functions
function saveAuth(user) {
    localStorage.setItem(AUTH_KEY, JSON.stringify(user));
    console.log('💾 User saved to auth:', user);
    updateNavAuth(); // Update navigation immediately
}

function getAuth() {
    try { 
        const user = JSON.parse(localStorage.getItem(AUTH_KEY));
        console.log('🔍 Retrieved user from auth:', user);
        return user;
    } catch { 
        return null; 
    }
}

function clearAuth() {
    console.log('🧹 Clearing auth data...');
    localStorage.removeItem(AUTH_KEY);
    localStorage.removeItem('lastPlan');
    localStorage.removeItem('recentPlans');
    updateNavAuth(); // Update navigation immediately
}

function isLoggedIn() {
    const user = getAuth();
    const loggedIn = !!(user && user.user_id);
    console.log('🔐 Login status:', loggedIn, 'User:', user);
    return loggedIn;
}

function requireAuth(redirectTo = 'login.html') {
    if (!isLoggedIn()) {
        console.log('🚫 Auth required but user not logged in');
        showStatus('Please login to access this page', 'error');
        setTimeout(() => {
            const currentPage = window.location.pathname.split('/').pop();
            window.location.href = `${redirectTo}?redirect=${encodeURIComponent(currentPage)}`;
        }, 1500);
        return false;
    }
    return true;
}

function updateNavAuth() {
    const user = getAuth();
    
    // Desktop navigation elements
    const loggedInNav = document.getElementById('loggedInNav');
    const loggedOutNav = document.getElementById('loggedOutNav');
    const userName = document.getElementById('userName');
    
    // Mobile navigation elements
    const loggedInNavMobile = document.getElementById('loggedInNavMobile');
    const loggedOutNavMobile = document.getElementById('loggedOutNavMobile');
    const userNameMobile = document.getElementById('userNameMobile');
    
    // Welcome message
    const welcomeMessage = document.getElementById('welcomeMessage');

    console.log('🔄 updateNavAuth() called');
    console.log('📊 User data:', user);
    console.log('📍 Navigation elements found:', {
        loggedInNav: !!loggedInNav,
        loggedOutNav: !!loggedOutNav,
        loggedInNavMobile: !!loggedInNavMobile,
        loggedOutNavMobile: !!loggedOutNavMobile,
        userName: !!userName,
        userNameMobile: !!userNameMobile,
        welcomeMessage: !!welcomeMessage
    });

    if (user && user.name) {
        console.log('✅ User is logged in:', user.name);
        
        // Show logged in navigation
        if (loggedInNav) {
            loggedInNav.classList.remove('hidden');
            console.log('✅ Showing loggedInNav');
        }
        if (loggedOutNav) {
            loggedOutNav.classList.add('hidden');
            console.log('✅ Hiding loggedOutNav');
        }
        if (loggedInNavMobile) {
            loggedInNavMobile.classList.remove('hidden');
            console.log('✅ Showing loggedInNavMobile');
        }
        if (loggedOutNavMobile) {
            loggedOutNavMobile.classList.add('hidden');
            console.log('✅ Hiding loggedOutNavMobile');
        }
        
        // Update user name
        if (userName) {
            userName.textContent = user.name;
            console.log('✅ Updated userName:', user.name);
        }
        if (userNameMobile) {
            userNameMobile.textContent = user.name;
            console.log('✅ Updated userNameMobile:', user.name);
        }
        
        // Update welcome message
        if (welcomeMessage) {
            welcomeMessage.textContent = `Welcome back, ${user.name}!`;
            console.log('✅ Updated welcome message');
        }
        
    } else {
        console.log('❌ User not logged in, showing logged out navigation');
        
        // Show logged out navigation
        if (loggedInNav) {
            loggedInNav.classList.add('hidden');
            console.log('✅ Hiding loggedInNav');
        }
        if (loggedOutNav) {
            loggedOutNav.classList.remove('hidden');
            console.log('✅ Showing loggedOutNav');
        }
        if (loggedInNavMobile) {
            loggedInNavMobile.classList.add('hidden');
            console.log('✅ Hiding loggedInNavMobile');
        }
        if (loggedOutNavMobile) {
            loggedOutNavMobile.classList.remove('hidden');
            console.log('✅ Showing loggedOutNavMobile');
        }
        
        // Reset welcome message
        if (welcomeMessage) {
            welcomeMessage.textContent = 'Welcome to Fitness Planner!';
            console.log('✅ Reset welcome message');
        }
    }
    
    console.log('🔄 Navigation update complete');
}

// --- ROUTE PROTECTION LOGIC ---
function protectRoutes() {
    const protectedPages = ['goal.html', 'plan.html', 'progress.html', 'profile.html', 'workouts.html'];
    const currentPage = window.location.pathname.split('/').pop();
    
    console.log(`🛡️ Route protection checking: ${currentPage}`);
    console.log(`🔐 Protected pages: ${protectedPages}`);
    console.log(`👤 User logged in: ${isLoggedIn()}`);
    
    if (protectedPages.includes(currentPage) && !isLoggedIn()) {
        console.log('🚫 Access denied - redirecting to login');
        showStatus('Please login to access this page', 'error');
        setTimeout(() => {
            window.location.href = `login.html?redirect=${encodeURIComponent(currentPage)}`;
        }, 1500);
        return false;
    }
    
    return true;
}

// --- UTILITY FUNCTIONS ---
function showStatus(message, type = 'info') {
    const statusMessage = document.getElementById('statusMessage');
    const statusText = document.getElementById('statusText');
    const statusIcon = document.getElementById('statusIcon');
    
    if (!statusText || !statusMessage) {
        console.log('❌ Status elements not found');
        return;
    }
    
    statusText.textContent = message;
    statusMessage.classList.remove('hidden');
    
    // Set icon based on type
    if (statusIcon) {
        if (type === 'success') {
            statusIcon.innerHTML = '✅';
            statusMessage.querySelector('.border-l-4').className = 'border-l-4 border-green-500';
        } else if (type === 'error') {
            statusIcon.innerHTML = '❌';
            statusMessage.querySelector('.border-l-4').className = 'border-l-4 border-red-500';
        } else {
            statusIcon.innerHTML = 'ℹ️';
            statusMessage.querySelector('.border-l-4').className = 'border-l-4 border-primary';
        }
    }
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        statusMessage.classList.add('hidden');
    }, 5000);
}

function setLoading(button, isLoading) {
    if (!button) return;
    
    if (isLoading) {
        button.disabled = true;
        button.textContent = button.textContent.includes('Generating') ? 'Generating...' : 'Evaluating...';
        button.classList.add('opacity-50', 'cursor-not-allowed');
    } else {
        button.disabled = false;
        button.textContent = button.textContent.includes('Generating') ? 'Generate My Plan' : 'Evaluate My Progress';
        button.classList.remove('opacity-50', 'cursor-not-allowed');
    }
}

function renderMarkdown(content, element) {
    if (!element) return;
    
    // Simple markdown rendering for basic formatting
    let html = content
        .replace(/### (.*)/g, '<h3 class="text-lg font-semibold text-gray-900 mt-4 mb-2">$1</h3>')
        .replace(/## (.*)/g, '<h2 class="text-xl font-semibold text-gray-900 mt-6 mb-3">$1</h2>')
        .replace(/# (.*)/g, '<h1 class="text-2xl font-bold text-gray-900 mt-8 mb-4">$1</h1>')
        .replace(/\*\*(.*?)\*\*/g, '<strong class="font-semibold text-gray-900">$1</strong>')
        .replace(/\*(.*?)\*/g, '<em class="italic">$1</em>')
        .replace(/\n\n/g, '</p><p class="mb-4">')
        .replace(/\n/g, '<br>');
    
    // Wrap in paragraph if not already wrapped
    if (!html.startsWith('<')) {
        html = `<p class="mb-4">${html}</p>`;
    }
    
    element.innerHTML = html;
}

// --- API FUNCTIONS ---
async function generatePlan(goal, preferences) {
    // Require authentication for plan generation
    if (!requireAuth('login.html?redirect=goal.html')) {
        throw new Error('Authentication required');
    }

    try {
        const response = await fetch(`${API_BASE_URL}/generate-plan`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ goal: goal, preferences: preferences || {} }),
            credentials: 'include'
        });
        
        // Check for authentication errors
        if (response.status === 401) {
            clearAuth();
            showStatus('Session expired. Please login again.', 'error');
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 2000);
            throw new Error('Authentication failed');
        }
        
        const data = await response.json();
        
        if (data.status === 'success') {
            return data;
        } else {
            throw new Error(data.message || 'Failed to generate plan');
        }
    } catch (error) {
        console.error('Error generating plan:', error);
        throw error;
    }
}

async function evaluateProgress(progressData) {
    // Require authentication for progress evaluation
    if (!requireAuth('login.html?redirect=progress.html')) {
        throw new Error('Authentication required');
    }

    try {
        const response = await fetch(`${API_BASE_URL}/evaluate-progress`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ progress_data: progressData }),
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            return data;
        } else {
            throw new Error(data.message || 'Failed to evaluate progress');
        }
    } catch (error) {
        console.error('Error evaluating progress:', error);
        throw error;
    }
}

// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Fitness Plan Generator initialized');
    
    // Initialize authentication
    updateNavAuth();
    protectRoutes();
    
    // Test API connection
    fetch(`${API_BASE_URL.replace('/api', '')}/health`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'healthy') {
                console.log('✅ API connection successful');
            }
        })
        .catch(error => {
            console.warn('❌ API connection failed:', error);
            showStatus('Warning: Backend API not available. Please start the Flask server.', 'error');
        });

    // Setup logout handlers
    const logoutNav = document.getElementById('logoutNav');
    const logoutNavMobile = document.getElementById('logoutNavMobile');
    
    const handleLogout = async () => {
        console.log('🚪 Logging out user...');
        
        try {
            await fetch(`${API_BASE_URL}/logout`, { 
                method: 'POST', 
                credentials: 'include' 
            });
            console.log('✅ Backend logout successful');
        } catch (error) {
            console.log('❌ Backend logout failed, clearing local session anyway');
        }
        
        clearAuth();
        showStatus('Logged out successfully', 'success');
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 1000);
    };

    if (logoutNav) logoutNav.addEventListener('click', handleLogout);
    if (logoutNavMobile) logoutNavMobile.addEventListener('click', handleLogout);

    // Mobile menu functionality
    const menuBtn = document.getElementById('menuBtn');
    const mobileNav = document.getElementById('mobileNav');
    if (menuBtn && mobileNav) {
        menuBtn.addEventListener('click', () => {
            mobileNav.classList.toggle('hidden');
        });
    }

    // Print functionality
    const printBtn = document.getElementById('printBtn') || document.getElementById('printBtn2');
    if (printBtn) {
        printBtn.addEventListener('click', () => window.print());
    }
});

// --- REGISTRATION ---
const registerForm = document.getElementById('registerForm');
if (registerForm) {
    registerForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        console.log('=== REGISTRATION FORM SUBMITTED ===');
        
        // Collect form data
        const formData = {
            email: document.getElementById('email').value,
            password: document.getElementById('password').value,
            name: document.getElementById('name').value,
            fitness_level: document.getElementById('fitness_level').value,
            equipment: Array.from(document.querySelectorAll('input[name="equipment"]:checked')).map(cb => cb.value),
            goals: Array.from(document.querySelectorAll('input[name="goals"]:checked')).map(cb => cb.value)
        };
        
        console.log('Form data collected:', formData);
        
        // Validate required fields
        if (!formData.email || !formData.password || !formData.name) {
            console.log('❌ Missing required fields');
            showStatus('Please fill in all required fields', 'error');
            return;
        }
        
        const statusDiv = document.getElementById('registerStatus');
        statusDiv.textContent = 'Creating account...';
        statusDiv.className = 'text-blue-600';
        
        try {
            console.log('📤 Sending registration request to backend...');
            
            const response = await fetch(`${API_BASE_URL}/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(formData)
            });
            
            console.log('📥 Response received, status:', response.status);
            
            const result = await response.json();
            console.log('📄 Server response:', result);
            
            if (result.status === 'success') {
                statusDiv.textContent = 'Account created successfully! Redirecting...';
                statusDiv.className = 'text-green-600';
                
                // Auto-login after successful registration
                saveAuth({ 
                    name: result.name, 
                    email: result.email, 
                    user_id: result.user_id 
                });
                
                setTimeout(() => {
                    window.location.href = 'index.html';
                }, 2000);
            } else {
                statusDiv.textContent = `Error: ${result.message}`;
                statusDiv.className = 'text-red-600';
                if (result.errors) {
                    console.log('Validation errors:', result.errors);
                }
            }
        } catch (error) {
            console.error('💥 Registration fetch error:', error);
            statusDiv.textContent = 'Network error. Please check console and try again.';
            statusDiv.className = 'text-red-600';
        }
    });
}

// --- LOGIN ---
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        console.log('=== LOGIN FORM SUBMITTED ===');
        
        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;
        const remember = document.getElementById('remember') ? document.getElementById('remember').checked : false;
        const payload = { email, password, remember };
        
        console.log('Login payload:', payload);
        
        const statusEl = document.getElementById('loginStatus');
        statusEl.textContent = 'Logging in...';
        statusEl.className = 'text-blue-600';
        
        try {
            const res = await fetch(`${API_BASE_URL}/login`, {
                method: 'POST', 
                headers: { 
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                }, 
                body: JSON.stringify(payload), 
                credentials: 'include'
            });
            
            console.log('📥 Login response status:', res.status);
            
            const data = await res.json();
            console.log('📄 Login response data:', data);
            
            if (data.status === 'success') {
                // Save user data and update navigation
                saveAuth({ 
                    name: data.name, 
                    email: email, 
                    user_id: data.user_id 
                });
                
                statusEl.textContent = 'Logged in successfully! Redirecting...';
                statusEl.className = 'text-green-600';
                
                setTimeout(() => { 
                    const urlParams = new URLSearchParams(window.location.search);
                    const redirect = urlParams.get('redirect') || 'index.html';
                    console.log('🔄 Redirecting to:', redirect);
                    window.location.href = redirect;
                }, 1200);
            } else {
                statusEl.textContent = data.message || 'Login failed.';
                statusEl.className = 'text-red-600';
            }
        } catch (err) {
            console.error('💥 Login fetch error:', err);
            statusEl.textContent = 'Network error. Please check console.';
            statusEl.className = 'text-red-600';
        }
    });
}

// --- PROFILE MANAGEMENT ---
const profileForm = document.getElementById('profileForm');
if (profileForm) {
    // Require authentication for profile page
    if (!requireAuth()) return;

    async function loadProfile() {
        try {
            const res = await fetch(`${API_BASE_URL}/profile`, { 
                method: 'GET', 
                credentials: 'include' 
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                // Populate form with user data
                if (profileForm.name) profileForm.name.value = data.profile.name || '';
                if (profileForm.fitness_level) profileForm.fitness_level.value = data.profile.fitness_level || 'beginner';
                
                // Set equipment checkboxes
                Array.from(profileForm.querySelectorAll('input[name="equipment"]')).forEach(i => {
                    i.checked = (data.profile.equipment || []).includes(i.value);
                });
                
                // Set goals checkboxes
                Array.from(profileForm.querySelectorAll('input[name="goals"]')).forEach(i => {
                    i.checked = (data.profile.goals || []).includes(i.value);
                });
            }
        } catch (error) {
            console.error('Error loading profile:', error);
            showStatus('Failed to load profile', 'error');
        }
    }

    loadProfile();

    profileForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!requireAuth()) return;

        const name = profileForm.name.value.trim();
        const fitness_level = profileForm.fitness_level.value;
        const equipment = Array.from(profileForm.querySelectorAll('input[name="equipment"]:checked')).map(i => i.value);
        const goals = Array.from(profileForm.querySelectorAll('input[name="goals"]:checked')).map(i => i.value);
        const payload = { name, fitness_level, equipment, goals };
        
        const statusEl = document.getElementById('profileStatus');
        statusEl.textContent = 'Updating profile...';
        statusEl.className = 'text-blue-600';
        
        try {
            const res = await fetch(`${API_BASE_URL}/profile`, {
                method: 'PUT', 
                headers: { 
                    'Content-Type': 'application/json' 
                }, 
                body: JSON.stringify(payload), 
                credentials: 'include'
            });
            
            const data = await res.json();
            
            if (data.status === 'success') {
                statusEl.textContent = 'Profile updated successfully!';
                statusEl.className = 'text-green-600';
                
                // Update local storage with new name
                const currentUser = getAuth();
                if (currentUser) {
                    currentUser.name = name;
                    saveAuth(currentUser);
                }
            } else {
                statusEl.textContent = data.message || 'Profile update failed.';
                statusEl.className = 'text-red-600';
            }
        } catch (err) {
            statusEl.textContent = 'Profile update error.';
            statusEl.className = 'text-red-600';
        }
    });
}



// --- PLAN GENERATION FORM ---
const planForm = document.getElementById('planForm');
const generateBtn = document.getElementById('generateBtn');
const planResults = document.getElementById('planResults');
const planSkeleton = document.getElementById('planSkeleton');

if (planForm) {
    planForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Require authentication for plan generation
        if (!requireAuth('login.html?redirect=goal.html')) return;
        
        const goal = document.getElementById('goalInput').value.trim();
        const equipment = document.getElementById('prefEquipment') ? document.getElementById('prefEquipment').value.trim() : '';
        const difficulty = document.getElementById('prefDifficulty') ? document.getElementById('prefDifficulty').value.trim() : '';
        const goalError = document.getElementById('goalError');

        if (!goal || goal.length < 10) {
            if (goalError) goalError.classList.remove('hidden');
            showStatus('Please enter a more detailed goal (≥ 10 chars)', 'error');
            return;
        }
        if (goalError) goalError.classList.add('hidden');
        
        if (generateBtn) setLoading(generateBtn, true);
        if (planResults) planResults.classList.add('hidden');
        if (planSkeleton) planSkeleton.classList.remove('hidden');
        
        try {
            const preferences = {};
            if (equipment) preferences.equipment = equipment;
            if (difficulty) preferences.difficulty = difficulty;
            
            const result = await generatePlan(goal, preferences);
            
            // Persist the plan so plan.html can render it
            localStorage.setItem('lastPlan', JSON.stringify({
                goal,
                preferences,
                plan: result.plan,
                safety_notes: result.safety_notes,
                createdAt: new Date().toISOString()
            }));

            // Maintain recent plans list (max 5)
            const rec = JSON.parse(localStorage.getItem('recentPlans') || '[]');
            rec.unshift({ goal, createdAt: new Date().toISOString() });
            localStorage.setItem('recentPlans', JSON.stringify(rec.slice(0, 5)));

            // Navigate to plan page
            window.location.href = 'plan.html';
            
        } catch (error) {
            showStatus(`Error: ${error.message}`, 'error');
        } finally {
            if (generateBtn) setLoading(generateBtn, false);
            if (planSkeleton) planSkeleton.classList.add('hidden');
        }
    });
}

// --- PROGRESS TRACKING FORM ---
const progressForm = document.getElementById('progressForm');
const evaluateBtn = document.getElementById('evaluateBtn');
const progressResults = document.getElementById('progressResults');
const progressSkeleton = document.getElementById('progressSkeleton');

if (progressForm) {
    progressForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Require authentication for progress tracking
        if (!requireAuth('login.html?redirect=progress.html')) return;
        
        const progressData = document.getElementById('progressInput').value.trim();
        if (!progressData) {
            showStatus('Please describe your progress', 'error');
            return;
        }
        
        if (evaluateBtn) setLoading(evaluateBtn, true);
        if (progressResults) progressResults.classList.add('hidden');
        if (progressSkeleton) progressSkeleton.classList.remove('hidden');
        
        try {
            const result = await evaluateProgress(progressData);
            
            // Display the evaluation
            const evaluationContent = document.getElementById('evaluationContent');
            const recommendationsContent = document.getElementById('recommendationsContent');
            
            if (evaluationContent) renderMarkdown(result.evaluation, evaluationContent);
            if (recommendationsContent) renderMarkdown(result.recommendations, recommendationsContent);
            
            if (progressResults) progressResults.classList.remove('hidden');
            showStatus('Progress evaluated successfully!', 'success');
            
        } catch (error) {
            showStatus(`Error: ${error.message}`, 'error');
        } finally {
            if (evaluateBtn) setLoading(evaluateBtn, false);
            if (progressSkeleton) progressSkeleton.classList.add('hidden');
        }
    });
}