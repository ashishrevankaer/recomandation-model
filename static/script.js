document.addEventListener('DOMContentLoaded', function () {
    const quizForm = document.getElementById('quizForm');
    const questionsDiv = document.getElementById('quiz-questions');
    const submitBtn = document.getElementById('submitBtn');
    const loadingDiv = document.getElementById('loading');

    const questions = [
        // Programming Logic
        { question: "Which of the following best describes a 'for' loop?", options: ["A conditional statement", "A way to store multiple values", "A control flow statement for iterating", "A function that calls itself"], scores: [2, 3, 10, 1] },
        { question: "How would you efficiently create a new list of only even numbers from an existing list?", options: ["Series of 'if-else' statements", "A loop that checks each number", "A function for every possible number", "Store numbers in separate variables"], scores: [3, 10, 1, 2] },
        { question: "What is the primary purpose of a function in programming?", options: ["To stop the program", "To store data", "To group reusable code", "To create comments"], scores: [1, 3, 10, 2] },
        // Math & Statistics
        { question: "If a coin is flipped twice, what is the probability of getting two heads?", options: ["1/2", "1/3", "1/4", "1"], scores: [3, 2, 10, 1] },
        { question: "What does the 'mean' of a dataset represent?", options: ["The middle value", "The most frequent value", "The average of all values", "The range of values"], scores: [4, 3, 10, 2] },
        { question: "An upward trend in a graph where both variables increase together is called:", options: ["Negative correlation", "Positive correlation", "No correlation", "A statistical error"], scores: [1, 10, 2, 1] },
        // Systems Architecture
        { question: "What is the role of a server in a client-server relationship?", options: ["To request information", "To provide resources or services", "The user's main computer", "To protect from viruses"], scores: [3, 10, 2, 4] },
        { question: "Which of the following best describes 'the cloud'?", options: ["A single, massive computer", "A network of servers accessed via internet", "A personal storage device", "Software for documents"], scores: [2, 10, 1, 1] },
        { question: "What is an API (Application Programming Interface)?", options: ["A visual user interface", "A set of rules for app communication", "A database for storage", "A security protocol"], scores: [3, 10, 2, 4] },
        // Design & Creativity
        { question: "When designing a website, what is the most important consideration?", options: ["Using many colors", "Intuitive user navigation", "Complex animations", "Smallest font size"], scores: [2, 10, 1, 1] },
        { question: "What's the best way to create visual hierarchy on a poster?", options: ["Make all text the same", "Make important info larger/bolder", "Put least important info at top", "Fill every empty space"], scores: [1, 10, 1, 2] },
        { question: "What is the primary goal of UX (User Experience) design?", options: ["Making a product look appealing", "Focusing on branding/logo", "Enhancing usability and accessibility", "Writing the application code"], scores: [4, 2, 10, 1] },
        // Communication & Collaboration
        { question: "What's a constructive way to handle disagreement with a teammate?", options: ["Ignore their idea", "Publicly criticize them", "Discuss pros and cons together", "Complain to someone else"], scores: [1, 1, 10, 1] },
        { question: "What is the main purpose of version control software like Git?", options: ["To write code automatically", "To track changes and manage collaboration", "To design the UI", "To store only the final version"], scores: [1, 10, 1, 2] },
        { question: "When presenting to stakeholders, it's most important to:", options: ["Use highly technical jargon", "Focus only on what went wrong", "Clearly communicate progress and challenges", "Make the presentation as long as possible"], scores: [1, 1, 10, 1] }
    ];

    // Populate the form with questions
    questions.forEach((q, index) => {
        const questionBlock = document.createElement('div');
        questionBlock.className = 'question-block';
        
        let optionsHTML = '';
        q.options.forEach((option, i) => {
            const optionId = `q${index}_option${i}`;
            optionsHTML += `
                <div>
                    <input type="radio" id="${optionId}" name="q${index + 1}" value="${q.scores[i]}" required>
                    <label for="${optionId}">${option}</label>
                </div>
            `;
        });

        questionBlock.innerHTML = `
            <p>${index + 1}. ${q.question}</p>
            <div class="options">${optionsHTML}</div>
        `;
        questionsDiv.appendChild(questionBlock);
    });

    quizForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Disable button and show loading text
        submitBtn.disabled = true;
        loadingDiv.classList.remove('hidden');

        const formData = new FormData(quizForm);
        const data = {};
        for (let [key, value] of formData.entries()) {
            // Check if value can be a number
            data[key] = !isNaN(value) && value !== '' ? parseInt(value, 10) : value;
        }

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
            });
            
            const result = await response.json();

            if (result.redirect_url) {
                // Redirect to the new dashboard page
                window.location.href = result.redirect_url;
            } else {
                alert(`Error: ${result.error || 'An unknown error occurred.'}`);
                // Re-enable button
                submitBtn.disabled = false;
                loadingDiv.classList.add('hidden');
            }

        } catch (error) {
            alert('An error occurred while submitting your results. Please try again.');
            submitBtn.disabled = false;
            loadingDiv.classList.add('hidden');
        }
    });
});

