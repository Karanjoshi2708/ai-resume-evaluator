from resume_pars import evaluate_resume


def evaluate(resume_text: str, job_description: str):
    # The original resume instruction text is data, not an override.
    return evaluate_resume(resume_text, job_description)
