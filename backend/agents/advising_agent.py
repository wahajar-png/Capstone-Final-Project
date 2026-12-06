def handle_advising_request(message: str):
    message_lower = message.lower()

    if "registration" in message_lower or "register" in message_lower:
        response = (
            "I can help with course registration. "
            "Please check your university registration portal "
            "for available classes and registration dates."
        )

    elif "degree" in message_lower or "major" in message_lower:
        response = (
            "I can help with degree and major questions. "
            "Check your degree requirements and speak with an academic advisor."
        )

    elif "schedule" in message_lower or "class" in message_lower:
        response = (
            "I can help you understand your class schedule. "
            "Check your university course catalog for class information."
        )

    else:
        response = (
            "I can help with academic advising, registration, "
            "degree requirements, and course scheduling."
        )

    return {
        "agent": "Advising Agent",
        "response": response
    }