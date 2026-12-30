# StudyMate – Testing Guide

## 1. Environment Verification

Confirm that Python is installed:

`python --version`

Install the project dependencies:

`pip install -r requirements.txt`

## 2. Application Startup

Start the application:

`streamlit run app.py`

Verify that the application opens successfully in the browser.

## 3. Functional Testing

### Dashboard
- Verify that the dashboard loads.
- Check that application navigation works.

### Document Management
- Upload a valid PDF.
- Verify that document processing completes.
- Check that the uploaded document appears in the document section.

### AI Study Assistant
- Ask a question related to the uploaded document.
- Verify that the assistant generates a relevant answer.
- Check that document-based retrieval works.

### Study Planner
- Create a study task.
- Verify that the task appears in the task list.
- Check task management functionality.

### Data Persistence
- Restart the application.
- Verify that supported saved information remains available.

## 4. Evaluation

Run the evaluation script when the required evaluation configuration and data are available:

`python evaluate.py`

Review the generated evaluation results.

## 5. Expected Result

The application should start successfully, support its main study workflows, and handle valid user inputs without unexpected errors.

## 6. Testing Limitations

Results depend on valid API credentials, available dependencies, and supported input documents.