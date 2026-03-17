// Initialize the editor with template and existing content
function initializeEditor(templateId, existingContent) {
    console.log(`Initializing editor with template: ${templateId}`);
    
    // Add Experience Button
    document.getElementById('add-experience').addEventListener('click', function() {
        addExperienceField();
    });

    // Add Education Button
    document.getElementById('add-education').addEventListener('click', function() {
        addEducationField();
    });

    // Add Skill Button
    document.getElementById('add-skill').addEventListener('click', function() {
        addSkillField();
    });

    // If there's existing content, populate the fields
    if (existingContent) {
        // Personal info is already populated by the template
        // Experiences
        if (existingContent.experiences && existingContent.experiences.length > 0) {
            existingContent.experiences.forEach(exp => {
                addExperienceField(exp);
            });
        }
        // Education
        if (existingContent.education && existingContent.education.length > 0) {
            existingContent.education.forEach(edu => {
                addEducationField(edu);
            });
        }
        // Skills
        if (existingContent.skills && existingContent.skills.length > 0) {
            existingContent.skills.forEach(skill => {
                addSkillField(skill);
            });
        }
    }
}

// Add Experience Field
function addExperienceField(data = {}) {
    const experienceFields = document.getElementById('experience-fields');
    const index = experienceFields.children.length;
    
    const experienceField = document.createElement('div');
    experienceField.className = 'experience-field bg-gray-50 p-4 rounded-md';
    experienceField.innerHTML = `
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
                <label class="block text-sm font-medium text-gray-700">Job Title</label>
                <input type="text" name="experiences[${index}][job_title]" 
                       value="${data.job_title || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700">Company</label>
                <input type="text" name="experiences[${index}][company]" 
                       value="${data.company || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700">Start Date</label>
                <input type="text" name="experiences[${index}][start_date]" 
                       value="${data.start_date || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700">End Date</label>
                <input type="text" name="experiences[${index}][end_date]" 
                       value="${data.end_date || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div class="md:col-span-2">
                <label class="block text-sm font-medium text-gray-700">Description</label>
                <textarea name="experiences[${index}][description]" rows="3"
                          class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">${data.description || ''}</textarea>
            </div>
        </div>
        <div class="mt-2 text-right">
            <button type="button" class="remove-field text-sm text-red-600 hover:text-red-800">Remove</button>
        </div>
    `;
    
    experienceFields.appendChild(experienceField);
    
    // Add remove functionality
    experienceField.querySelector('.remove-field').addEventListener('click', function() {
        experienceField.remove();
        reindexFields('experience-fields', 'experiences');
    });
}

// Add Education Field
function addEducationField(data = {}) {
    const educationFields = document.getElementById('education-fields');
    const index = educationFields.children.length;
    
    const educationField = document.createElement('div');
    educationField.className = 'education-field bg-gray-50 p-4 rounded-md';
    educationField.innerHTML = `
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
                <label class="block text-sm font-medium text-gray-700">Degree</label>
                <input type="text" name="education[${index}][degree]" 
                       value="${data.degree || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700">Institution</label>
                <input type="text" name="education[${index}][institution]" 
                       value="${data.institution || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700">Graduation Year</label>
                <input type="text" name="education[${index}][graduation_year]" 
                       value="${data.graduation_year || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
        </div>
        <div class="mt-2 text-right">
            <button type="button" class="remove-field text-sm text-red-600 hover:text-red-800">Remove</button>
        </div>
    `;
    
    educationFields.appendChild(educationField);
    
    // Add remove functionality
    educationField.querySelector('.remove-field').addEventListener('click', function() {
        educationField.remove();
        reindexFields('education-fields', 'education');
    });
}

// Add Skill Field
function addSkillField(data = {}) {
    const skillFields = document.getElementById('skill-fields');
    const index = skillFields.children.length;
    
    const skillField = document.createElement('div');
    skillField.className = 'skill-field bg-gray-50 p-4 rounded-md';
    skillField.innerHTML = `
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
                <label class="block text-sm font-medium text-gray-700">Skill Name</label>
                <input type="text" name="skills[${index}][name]" 
                       value="${data.name || ''}" 
                       class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-700">Proficiency Level</label>
                <select name="skills[${index}][level]" 
                        class="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                    <option value="beginner" ${data.level === 'beginner' ? 'selected' : ''}>Beginner</option>
                    <option value="intermediate" ${data.level === 'intermediate' ? 'selected' : ''}>Intermediate</option>
                    <option value="advanced" ${data.level === 'advanced' ? 'selected' : ''}>Advanced</option>
                    <option value="expert" ${data.level === 'expert' ? 'selected' : ''}>Expert</option>
                </select>
            </div>
        </div>
        <div class="mt-2 text-right">
            <button type="button" class="remove-field text-sm text-red-600 hover:text-red-800">Remove</button>
        </div>
    `;
    
    skillFields.appendChild(skillField);
    
    // Add remove functionality
    skillField.querySelector('.remove-field').addEventListener('click', function() {
        skillField.remove();
        reindexFields('skill-fields', 'skills');
    });
}

// Reindex fields after deletion
function reindexFields(containerId, fieldName) {
    const container = document.getElementById(containerId);
    const fields = container.querySelectorAll(`.${fieldName}-field`);
    
    fields.forEach((field, index) => {
        // Update all input names with new index
        const inputs = field.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            const name = input.getAttribute('name');
            input.setAttribute('name', name.replace(/\[\d+\]/, `[${index}]`));
        });
    });
}

// Update preview
function updatePreview() {
    const formData = collectFormData();
    const preview = document.getElementById('resume-preview');
    
    // In a real app, you would render the preview based on the template
    preview.innerHTML = `
        <div class="space-y-6">
            <div class="text-center">
                <h1 class="text-2xl font-bold">${formData.name || 'Your Name'}</h1>
                <p class="text-gray-600">${formData.email || 'email@example.com'} | ${formData.phone || 'Phone'}</p>
            </div>
            
            <div>
                <h2 class="text-xl font-semibold border-b border-gray-200 pb-1">Professional Summary</h2>
                <p class="mt-2">${formData.summary || 'Enter your professional summary here'}</p>
            </div>
            
            <div>
                <h2 class="text-xl font-semibold border-b border-gray-200 pb-1">Work Experience</h2>
                ${getExperiencePreview(formData)}
            </div>
            
            <div>
                <h2 class="text-xl font-semibold border-b border-gray-200 pb-1">Education</h2>
                ${getEducationPreview(formData)}
            </div>
            
            <div>
                <h2 class="text-xl font-semibold border-b border-gray-200 pb-1">Skills</h2>
                ${getSkillsPreview(formData)}
            </div>
        </div>
    `;
}

function getExperiencePreview(formData) {
    const experiences = JSON.parse(formData.experiences || '[]');
    if (experiences.length === 0) return '<p>No experience added</p>';
    
    return experiences.map(exp => `
        <div class="mt-4">
            <h3 class="font-medium">${exp.job_title || 'Job Title'} at ${exp.company || 'Company'}</h3>
            <p class="text-gray-600 text-sm">${exp.start_date || 'Start'} - ${exp.end_date || 'End'}</p>
            <p class="mt-1">${exp.description || 'Description'}</p>
        </div>
    `).join('');
}

function getEducationPreview(formData) {
    const education = JSON.parse(formData.education || '[]');
    if (education.length === 0) return '<p>No education added</p>';
    
    return education.map(edu => `
        <div class="mt-4">
            <h3 class="font-medium">${edu.degree || 'Degree'}</h3>
            <p class="text-gray-600 text-sm">${edu.institution || 'Institution'} | ${edu.graduation_year || 'Year'}</p>
        </div>
    `).join('');
}

function getSkillsPreview(formData) {
    const skills = JSON.parse(formData.skills || '[]');
    if (skills.length === 0) return '<p>No skills added</p>';
    
    return '<ul class="list-disc list-inside">' + 
        skills.map(skill => `<li>${skill.name || 'Skill'} (${skill.level || 'Level'})</li>`).join('') + 
        '</ul>';
}

// Collect form data
function collectFormData() {
    const form = document.getElementById('resume-form');
    const formData = new FormData(form);
    const data = {};
    
    // Convert FormData to object
    for (const [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    return data;
}

function updatePreview() {
    const formData = collectFormData();
    const previewContainer = document.getElementById('resume-preview');
    
    // Generate HTML for preview
    let previewHTML = `
        <div class="a4-preview">
            <!-- Header Section -->
            <div class="text-center mb-8">
                ${formData.resume_image ? `<img src="${formData.resume_image}" class="w-32 h-32 rounded-full mx-auto mb-4">` : ''}
                <h1 class="text-2xl font-bold">${formData.name || 'Your Name'}</h1>
                <p class="text-gray-600">${[formData.email, formData.phone].filter(Boolean).join(' | ')}</p>
                ${formData.linkedin ? `<p class="text-blue-600"><a href="${formData.linkedin}" target="_blank">LinkedIn Profile</a></p>` : ''}
            </div>
            
            <!-- Add other sections similarly -->
        </div>
    `;
    
    previewContainer.innerHTML = previewHTML;
}

// Enhanced field collection
function collectFormData() {
    const form = document.getElementById('resume-form');
    const formData = new FormData(form);
    const data = {};
    
    // Process form data
    formData.forEach((value, key) => {
        // Handle nested fields (like experiences[0][job_title])
        if (key.includes('[')) {
            const [parent, index, child] = key.match(/(\w+)\[(\d+)\]\[(\w+)\]/).slice(1);
            data[parent] = data[parent] || [];
            data[parent][index] = data[parent][index] || {};
            data[parent][index][child] = value;
        } else {
            data[key] = value;
        }
    });
    
    return data;
}

// Initialize print functionality
function setupPrint() {
    document.getElementById('print-btn').addEventListener('click', () => {
        const printWindow = window.open('', '_blank');
        const previewContent = document.getElementById('resume-preview').innerHTML;
        
        printWindow.document.write(`
            <!DOCTYPE html>
            <html>
            <head>
                <title>Resume Print</title>
                <style>
                    ${document.querySelector('style').innerHTML}
                </style>
            </head>
            <body>
                ${previewContent}
                <script>
                    window.onload = function() { window.print(); }
                </script>
            </body>
            </html>
        `);
    });
}

async function generatePDF() {
    try {
        const formData = collectFormData();
        
        // Show loading state
        document.getElementById('download-btn').innerHTML = 'Generating...';
        
        const response = await fetch('/generate_pdf', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'resume.pdf';
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        } else {
            const error = await response.json();
            showAlert(error.error || 'Error generating PDF', 'error');
        }
    } catch (error) {
        showAlert('Error generating PDF: ' + error.message, 'error');
    } finally {
        document.getElementById('download-btn').innerHTML = 'Download';
    }
}

document.getElementById('download-btn').addEventListener('click', generatePDF);
