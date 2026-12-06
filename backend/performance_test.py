
import csv
import json
import time
import urllib.request
import statistics
from datetime import datetime


URL = "http://127.0.0.1:8000/chat"

TEST_MESSAGES = [
    "I need help registering for classes",
    "I have a question about my degree",
    "Can you help me choose courses?",
    "I need help with my major",
    "I have questions about registration",
    "Can you explain my class schedule?",
    "I need academic advising",
    "How do I register for a course?",
    "I need help planning my schedule",
    "I have a question about course requirements",
    "Can you help me understand my degree?",
    "I need information about my classes",
    "How can I contact an academic advisor?",
    "I need help selecting my courses",
    "Can you explain registration?",
    "I have questions about my major",
    "Help me understand my academic schedule",
    "I need assistance with course selection",
    "What should I know about degree requirements?",
    "I need help with academic planning"
]

response_times = []
successful_requests = 0
failed_requests = 0
request_results = []

print("Starting 20-request performance test...\n")

for number, message in enumerate(TEST_MESSAGES, start=1):

    payload = json.dumps({"message": message}).encode("utf-8")

    request = urllib.request.Request(
        URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    start_time = time.perf_counter()
    status = "FAILED"
    response_status = ""
    error_message = ""

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            duration = time.perf_counter() - start_time
            response_status = response.status

            response_times.append(duration)

            if response.status == 200 and result.get("status") == "Request completed":
                successful_requests += 1
                status = "SUCCESS"
            else:
                failed_requests += 1
                error_message = "Unexpected response"
    
    except Exception as error:
        duration = time.perf_counter() - start_time
        failed_requests += 1
        error_message = str(error)

    request_results.append({
        "request_number": number,
        "message": message,
        "status": status,
        "http_status": response_status,
        "response_time_seconds": round(duration, 4),
        "error": error_message
    })

    print(
        f"Request {number:02d}: {status} | "
        f"Response time: {duration:.4f} seconds"
    )


total_requests = len(TEST_MESSAGES)

print("\n========== PERFORMANCE RESULTS ==========")
print(f"Total requests: {total_requests}")
print(f"Successful requests: {successful_requests}")
print(f"Failed requests: {failed_requests}")

if response_times:
    average = statistics.mean(response_times)
    fastest = min(response_times)
    slowest = max(response_times)

    print(f"Average response time: {average:.4f} seconds")
    print(f"Fastest response time: {fastest:.4f} seconds")
    print(f"Slowest response time: {slowest:.4f} seconds")

    summary = {
        "test_date": datetime.now().isoformat(timespec="seconds"),
        "total_requests": total_requests,
        "successful_requests": successful_requests,
        "failed_requests": failed_requests,
        "success_rate_percent": round(
            successful_requests / total_requests * 100, 2
        ),
        "average_response_time_seconds": round(average, 4),
        "fastest_response_time_seconds": round(fastest, 4),
        "slowest_response_time_seconds": round(slowest, 4)
    }

    with open("backend/performance_summary.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=summary.keys())
        writer.writeheader()
        writer.writerow(summary)

with open("backend/performance_requests.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=request_results[0].keys())
    writer.writeheader()
    writer.writerows(request_results)

print("\nResults saved:")
print("backend/performance_summary.csv")
print("backend/performance_requests.csv")
print("==========================================")
