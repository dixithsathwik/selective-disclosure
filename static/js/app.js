// Global variables
let currentDocumentId = null;
let currentCid = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeUploadArea();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Upload form
    document.getElementById('uploadForm').addEventListener('submit', handleDocumentUpload);
    
    // Claims form
    document.getElementById('claimsForm').addEventListener('submit', handleClaimGeneration);
    
    // Verify form
    document.getElementById('verifyForm').addEventListener('submit', handleClaimVerification);
}

// Initialize upload area with drag and drop
function initializeUploadArea() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('documentFile');
    
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            updateUploadAreaText(files[0].name);
        }
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            updateUploadAreaText(e.target.files[0].name);
        }
    });
}

// Update upload area text
function updateUploadAreaText(filename) {
    const uploadArea = document.getElementById('uploadArea');
    
    // Update the icon
    const icon = uploadArea.querySelector('i');
    if (icon) {
        icon.className = 'fas fa-file fa-3x text-success mb-3';
    }
    
    // Update the first paragraph (upload instruction)
    const paragraphs = uploadArea.querySelectorAll('p');
    if (paragraphs.length > 0) {
        paragraphs[0].innerHTML = `<strong>${filename}</strong>`;
    }
    
    // Update the second paragraph (file info)
    if (paragraphs.length > 1) {
        paragraphs[1].innerHTML = 'Click to change file';
        paragraphs[1].className = 'text-muted small mt-2';
    }
}

// Handle document upload
async function handleDocumentUpload(e) {
    e.preventDefault();
    
    const formData = new FormData();
    const fileInput = document.getElementById('documentFile');
    const documentType = document.getElementById('documentType').value;
    const userId = document.getElementById('userId').value;
    
    if (!fileInput.files[0]) {
        showAlert('Please select a file', 'danger');
        return;
    }
    
    // Convert file to base64
    const file = fileInput.files[0];
    const base64Data = await fileToBase64(file);
    
    const requestData = {
        document: base64Data,
        document_type: documentType,
        user_id: userId,
        filename: file.name
    };
    
    try {
        showLoading('Uploading and verifying document...');
        
        const response = await fetch('/issuer/verify_doc', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            currentDocumentId = result.document_id;
            currentCid = result.cid;
            
            document.getElementById('documentId').textContent = result.document_id;
            document.getElementById('documentCid').textContent = result.cid;
            document.getElementById('uploadResult').style.display = 'block';
            
            showAlert('Document verified successfully!', 'success');
        } else {
            showAlert(result.error || 'Upload failed', 'danger');
        }
    } catch (error) {
        showAlert('Upload failed: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Handle claim generation
async function handleClaimGeneration(e) {
    e.preventDefault();
    
    if (!currentDocumentId) {
        showAlert('Please upload a document first', 'warning');
        return;
    }
    
    const claimType = document.getElementById('claimType').value;
    const subjectId = document.getElementById('subjectId').value;
    
    const requestData = {
        document_id: currentDocumentId,
        claims: [{
            claim_type: claimType,
            subject_id: subjectId,
            claim_data: {
                claim_type: claimType,
                subject_id: subjectId
            }
        }]
    };
    
    try {
        showLoading('Generating claim token...');
        
        const response = await fetch('/issuer/generate_claims', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            const token = result.tokens[0].token;
            document.getElementById('claimToken').textContent = token;
            document.getElementById('tokenResult').style.display = 'block';
            
            showAlert('Claim token generated successfully!', 'success');
        } else {
            showAlert(result.error || 'Token generation failed', 'danger');
        }
    } catch (error) {
        showAlert('Token generation failed: ' + error.message, 'danger');
    } finally {
        hideLoading();
    }
}

// Handle claim verification
async function handleClaimVerification(e) {
    e.preventDefault();
    
    const token = document.getElementById('verifyToken').value.trim();
    const requiredClaim = document.getElementById('requiredClaim').value.trim();
    
    if (!token) {
        showAlert('Please enter a token', 'warning');
        return;
    }
    
    const requestData = {
        token: token
    };
    
    if (requiredClaim) {
        requestData.required_claim = requiredClaim;
    }
    
    try {
        showLoading('Verifying claim...');
        
        const response = await fetch('/verifier/verify_claim', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });
        
        const result = await response.json();
        
        if (response.ok && result.verified) {
            displayVerificationResult(result, 'success');
        } else {
            displayVerificationResult(result, 'danger');
        }
    } catch (error) {
        displayVerificationResult({error: 'Verification failed: ' + error.message}, 'danger');
    } finally {
        hideLoading();
    }
}

// Display verification result
function displayVerificationResult(result, alertType) {
    const verifyAlert = document.getElementById('verifyAlert');
    const verifyTitle = document.getElementById('verifyTitle');
    const verifyDetails = document.getElementById('verifyDetails');
    
    verifyAlert.className = `alert alert-${alertType}`;
    
    if (result.verified) {
        verifyTitle.innerHTML = '<i class="fas fa-check-circle me-2"></i>Claim Verified Successfully!';
        verifyDetails.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <strong>Claim:</strong> ${result.claim}<br>
                    <strong>Issuer:</strong> ${result.issuer}<br>
                    <strong>Subject:</strong> ${result.subject}
                </div>
                <div class="col-md-6">
                    <strong>Issued At:</strong> ${new Date(result.issued_at * 1000).toLocaleString()}<br>
                    <strong>Expires At:</strong> ${new Date(result.expires_at * 1000).toLocaleString()}<br>
                    <strong>Verified At:</strong> ${new Date(result.verification_timestamp * 1000).toLocaleString()}
                </div>
            </div>
        `;
    } else {
        verifyTitle.innerHTML = '<i class="fas fa-times-circle me-2"></i>Claim Verification Failed';
        verifyDetails.innerHTML = `<p>${result.error || 'Unknown error occurred'}</p>`;
    }
    
    document.getElementById('verifyResult').style.display = 'block';
}

// Generate claims (called from upload result)
function generateClaims() {
    document.getElementById('claims').style.display = 'block';
    document.getElementById('subjectId').value = document.getElementById('userId').value;
    scrollToSection('claims');
}

// Copy token to clipboard
function copyToken() {
    const token = document.getElementById('claimToken').textContent;
    navigator.clipboard.writeText(token).then(() => {
        showAlert('Token copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy token', 'danger');
    });
}

// Utility functions
function fileToBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.readAsDataURL(file);
        reader.onload = () => {
            const base64 = reader.result.split(',')[1];
            resolve(base64);
        };
        reader.onerror = error => reject(error);
    });
}

function scrollToSection(sectionId) {
    document.getElementById(sectionId).scrollIntoView({ behavior: 'smooth' });
}

function showAlert(message, type) {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert-dismissible');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function showLoading(message) {
    const loadingDiv = document.createElement('div');
    loadingDiv.id = 'loadingOverlay';
    loadingDiv.className = 'position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center';
    loadingDiv.style.cssText = 'background-color: rgba(0,0,0,0.5); z-index: 9999;';
    loadingDiv.innerHTML = `
        <div class="bg-white p-4 rounded shadow text-center">
            <div class="spinner-border text-primary mb-3" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mb-0">${message}</p>
        </div>
    `;
    
    document.body.appendChild(loadingDiv);
}

function hideLoading() {
    const loadingDiv = document.getElementById('loadingOverlay');
    if (loadingDiv) {
        loadingDiv.remove();
    }
}
