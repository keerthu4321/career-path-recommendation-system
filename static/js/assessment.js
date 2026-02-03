document.addEventListener('DOMContentLoaded', () => {
    const assessmentForm = document.getElementById('assessmentForm');
    const steps = document.querySelectorAll('.step-card');
    const nextBtn = document.getElementById('nextBtn');
    const prevBtn = document.getElementById('prevBtn');
    const progress = document.getElementById('assessmentProgress');
    const currentStepHeader = document.getElementById('currentStepHeader');
    const stepName = document.getElementById('stepName');

    const stepTitles = [
        "Academic Profile",
        "Technical Skills",
        "Interests & Hobbies",
        "Career Goals"
    ];

    let currentStep = 1;
    const totalSteps = steps.length;

    const updateUI = () => {
        // Update steps visibility
        steps.forEach(step => {
            step.classList.remove('active');
            if (parseInt(step.getAttribute('data-step')) === currentStep) {
                step.classList.add('active');
            }
        });

        // Update progress bar
        const progressPercentage = (currentStep / totalSteps) * 100;
        progress.style.width = `${progressPercentage}%`;

        // Update headers
        currentStepHeader.innerText = currentStep;
        stepName.innerText = stepTitles[currentStep - 1];

        // Update buttons
        prevBtn.disabled = currentStep === 1;

        if (currentStep === totalSteps) {
            nextBtn.innerText = "Submit Assessment";
            nextBtn.classList.remove('btn-primary');
            nextBtn.classList.add('btn-success');
        } else {
            nextBtn.innerText = "Next";
            nextBtn.classList.remove('btn-success');
            nextBtn.classList.add('btn-primary');
        }
    };

    nextBtn.addEventListener('click', () => {
        if (currentStep < totalSteps) {
            currentStep++;
            updateUI();
        } else {
            // Handle form submission
            submitAssessment();
        }
    });

    const submitAssessment = async () => {
        const formData = new FormData(assessmentForm);
        const data = {
            tenth_percentage: parseFloat(formData.get('tenth_percentage')),
            twelfth_percentage: parseFloat(formData.get('twelfth_percentage')),
            stream: formData.get('stream'),
            logical_reasoning: parseInt(formData.get('logical_reasoning')),
            coding_skills: parseInt(formData.get('coding_skills')),
            communication_skills: parseInt(formData.get('communication_skills')),
            creative_writing: parseInt(formData.get('creative_writing')),
            interests: formData.getAll('interests'),
            work_environment: formData.get('work_environment'),
            career_goals: formData.get('career_goals')
        };

        nextBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...';
        nextBtn.disabled = true;

        try {
            const response = await authenticatedFetch('/api/assessment/', {
                method: 'POST',
                body: JSON.stringify(data)
            });

            if (response.ok) {
                window.location.href = '/results/';
            } else {
                const errData = await response.json();
                alert(`Error: ${JSON.stringify(errData)}`);
                nextBtn.innerText = "Submit Assessment";
                nextBtn.disabled = false;
            }
        } catch (error) {
            console.error('Submission failed', error);
            if (error.message === 'NO_TOKEN' || error.message === 'REFRESH_FAILED') {
                localStorage.removeItem('access_token');
                localStorage.removeItem('refresh_token');
                alert("Your session has expired. Please login again.");
                window.location.href = '/login/';
            } else {
                alert("An error occurred. Please try again.");
            }
            nextBtn.innerText = "Submit Assessment";
            nextBtn.disabled = false;
        }
    };

    prevBtn.addEventListener('click', () => {
        if (currentStep > 1) {
            currentStep--;
            updateUI();
        }
    });
});
