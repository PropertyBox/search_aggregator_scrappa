
# import asyncio
# import json
# from datetime import datetime, timedelta, timezone
# from urllib import response

# import httpx

# from app.clients.scrappa_client import ScrappaClient
# from app.core.config import settings


# published_after = (
#     datetime.now(timezone.utc) - timedelta(days=30)
# ).isoformat().replace("+00:00", "Z")

# def log_rate_limit_headers(response):
#     print(f"\nEndpoint: {response.request.url}")
#     print(f"Status: {response.status_code}")

#     headers_to_check = [
#         "Retry-After",
#         "X-RateLimit-Limit",
#         "X-RateLimit-Remaining",
#         "X-RateLimit-Reset",
#     ]

#     for header in headers_to_check:
#         value = response.headers.get(header)

#         if value is not None:
#             print(f"{header}: {value}")
# async def main():

#     if settings.scrappa_api_key is None:
#         raise RuntimeError("SCRAPPA_API_KEY is missing")

#     async with httpx.AsyncClient(
#         base_url=settings.scrappa_base_url,
#         headers={
#             "X-API-KEY": settings.scrappa_api_key.get_secret_value()
#         },
#         timeout=settings.request_timeout,
#     ) as http_client:

#         scrappa = ScrappaClient(http_client)

#         print("\nSending request to Scrappa...")

#         response = await scrappa.get(
#             "/youtube/search",
#             params={
#                 "query": "2 BHK flat tour Nizampet Hyderabad",
#                 "limit": 40,
#                 "page": 1,
#                 "type": "video",
#                 "gl": "IN",
#                 "hl": "en",
#                 "publishedAfter": published_after,
#             },
#         )
#         response = await http_client.get(
#     "/youtube/search",
#     params={"query": "flutter tutorial"}
# )

#         log_rate_limit_headers(response)

#         print("\n========== API RESPONSE ==========")

#         print("Response type:", type(response))
#         results = response.get("results", [])
#         videos = []
#         for item in results:
#             if item.get("type", "").lower() != "video":
#                 continue
#             video_id = item.get("id")
#             if not video_id:
#                 continue
#             video= {
#                   "title": item.get("title"),
#         "video_id": video_id,
#         "video_url": f"https://www.youtube.com/watch?v={video_id}",
#         "thumbnail": item.get("thumbnail"),
#         "duration": item.get("duration"),
#         "published_time": item.get("publishedTime"),
#         "channel_name": item.get("channel", {}).get("name"),
#         "channel_url": item.get("channel", {}).get("url"),
#         "is_short": item.get("isShort", False),
#             }
#             videos.append(video)
#         print(f"\nTotal videos found: {len(videos)}")
        
#         for video in videos:
#              print(json.dumps(video, indent=4, ensure_ascii=False))

#         print("\nFull response:")

#         print(json.dumps(
#             response,
#             indent=4,
#             ensure_ascii=False,
#             default=str,
#         ))

#         print("\n========== END RESPONSE ==========")


# if __name__ == "__main__":
#     asyncio.run(main())
# import asyncio
# import httpx
# from app.core.config import settings


# async def main():

#     async with httpx.AsyncClient(
#         base_url=settings.scrappa_base_url,
#         headers={
#             "X-API-KEY": settings.scrappa_api_key.get_secret_value()
#         },
#         timeout=settings.request_timeout,
#     ) as client:

#         async def send_request(number):

#             response = await client.get(
#                 "/youtube/search",
#                 params={
#                     "query": "2 BHK flat tour Nizampet Hyderabad",
#                     "limit": 10,
#                     "type": "video",
#                 },
#             )

#             print(
#                 f"Request {number} | "
#                 f"Status: {response.status_code} | "
#                 f"Credits: {response.headers.get('X-Credits-Charged')} | "
#                 f"Retry-After: {response.headers.get('Retry-After')}"
#             )

#             return response.status_code

#         results = await asyncio.gather(
#             *[
#         send_request(i)
#         for i in range(1, 6)
#     ]
#         )

#         print("\nFinal results:", results)


# if __name__ == "__main__":
#     asyncio.run(main())import asyncio

# import asyncio
# import time
# import httpx

# from app.core.config import settings


# TOTAL_REQUESTS = 10
# INTERVAL = 0.25


# async def test_rpm():

#     if settings.scrappa_api_key is None:
#         raise RuntimeError("SCRAPPA_API_KEY is missing")

#     headers = {
#         "X-API-KEY": settings.scrappa_api_key.get_secret_value(),
#         "Accept": "application/json",
#     }

#     async with httpx.AsyncClient(
#         base_url=settings.scrappa_base_url,
#         headers=headers,
#         timeout=settings.request_timeout,
#     ) as client:

#         print("\n========== SCRAPPA RPM TEST ==========")
#         print(f"Total requests: {TOTAL_REQUESTS}")
#         print(f"Interval: {INTERVAL} second")
#         print("Mode: Sequential")
#         print("======================================\n")

#         successful = 0
#         failed = 0
#         rate_limited = 0

#         for i in range(1, TOTAL_REQUESTS + 1):

#             start = time.perf_counter()

#             try:
#                 response = await client.get(
#                     "/youtube/search",
#                     params={
#                         "query": "2 BHK flat tour Nizampet Hyderabad",
#                         "limit": 10,
#                         "page": 1,
#                         "type": "video",
#                         "gl": "IN",
#                         "hl": "en",
#                     },
#                 )

#                 elapsed = time.perf_counter() - start

#                 status = response.status_code

#                 print(
#                     f"Request {i} | "
#                     f"Status: {status} | "
#                     f"Credits: {response.headers.get('X-Credits-Charged')} | "
#                     f"Retry-After: {response.headers.get('Retry-After')} | "
#                     f"Time: {elapsed:.2f}s"
#                 )

#                 if status == 200:
#                     successful += 1

#                 elif status == 429:
#                     rate_limited += 1

#                     print("\n429 RESPONSE DETECTED!")
#                     print("Response body:", response.text)
#                     print("Stopping test.")
#                     break

#                 else:
#                     failed += 1
#                     print("Response:", response.text[:500])

#             except httpx.RequestError as error:
#                 failed += 1
#                 print(f"Request {i} | Network error: {error}")

#             if i < TOTAL_REQUESTS and rate_limited == 0:
#                 await asyncio.sleep(INTERVAL)

#         print("\n========== FINAL SUMMARY ==========")
#         print(f"Successful: {successful}")
#         print(f"Failed: {failed}")
#         print(f"Rate limited (429): {rate_limited}")
#         print("===================================\n")


# if __name__ == "__main__":
#     asyncio.run(test_rpm())

import asyncio
import time
from urllib import response
import httpx

from app.core.config import settings


# TARGET_RPM = 120
# TEST_DURATION_SECONDS = 30

# TOTAL_REQUESTS = int(TARGET_RPM * TEST_DURATION_SECONDS / 60)

# # 60 RPM = 1 request per second
# INTERVAL = 60 / TARGET_RPM


# async def test_rpm():

#     if settings.scrappa_api_key is None:
#         raise RuntimeError("SCRAPPA_API_KEY is missing")

#     headers = {
#         "X-API-KEY": settings.scrappa_api_key.get_secret_value(),
#         "Accept": "application/json",
#     }

#     async with httpx.AsyncClient(
#         base_url=settings.scrappa_base_url,
#         headers=headers,
#         timeout=settings.request_timeout,
#     ) as client:

#         print("\n========== SCRAPPA RPM TEST ==========")
#         print(f"Target RPM: {TARGET_RPM}")
#         print(f"Total requests: {TOTAL_REQUESTS}")
#         print(f"Target interval: {INTERVAL:.2f}s")
#         print(f"Test duration: {TEST_DURATION_SECONDS}s")
#         print("Mode: Sequential")
#         print("======================================\n")

#         successful = 0
#         failed = 0
#         rate_limited = 0

#         request_start_times = []
#         test_start = time.perf_counter()

#         for i in range(1, TOTAL_REQUESTS + 1):

#             # Schedule request starts at fixed intervals
#             target_start = test_start + ((i - 1) * INTERVAL)

#             wait = target_start - time.perf_counter()

#             if wait > 0:
#                 await asyncio.sleep(wait)

#             start = time.perf_counter()
#             request_start_times.append(start)

#             try:
#                 response = await client.get(
#                     "/youtube/search",
#                     params={
#                         "query": "2 BHK flat tour Nizampet Hyderabad",
#                         "limit": 10,
#                         "page": 1,
#                         "type": "video",
#                         "gl": "IN",
#                         "hl": "en",
#                     },
#                 )

#                 elapsed = time.perf_counter() - start
#                 status = response.status_code

#                 start_gap = (
#                     request_start_times[-1] - request_start_times[-2]
#                     if len(request_start_times) > 1
#                     else 0
#                 )

#                 print(
#                     f"Request {i:02d} | "
#                     f"Status: {status} | "
#                     f"Credits: {response.headers.get('X-Credits-Charged')} | "
#                     f"Retry-After: {response.headers.get('Retry-After')} | "
#                     f"Time: {elapsed:.2f}s | "
#                     f"Start gap: {start_gap:.2f}s"
#                 )

#                 if status == 200:
#                     successful += 1

#                 elif status == 429:
#                     rate_limited += 1

#                     print("\n========== 429 DETECTED ==========")
#                     print("Response body:", response.text)
#                     print("\nRate-limit related headers:")

#                     for header in (
#                         "Retry-After",
#                         "X-RateLimit-Limit",
#                         "X-RateLimit-Remaining",
#                         "X-RateLimit-Reset",
#                     ):
#                         print(f"{header}: {response.headers.get(header)}")

#                     print("Stopping test.")
#                     break

#                 else:
#                     failed += 1
#                     print("Response:", response.text[:500])

#             except httpx.RequestError as error:
#                 failed += 1
#                 print(f"Request {i:02d} | Network error: {error}")

#         total_elapsed = time.perf_counter() - test_start

#         if len(request_start_times) > 1:
#             start_span = request_start_times[-1] - request_start_times[0]
#             actual_rpm = (
#                 (len(request_start_times) - 1) / start_span * 60
#                 if start_span > 0
#                 else 0
#             )
#         else:
#             actual_rpm = 0

#         print("\n========== FINAL SUMMARY ==========")
#         print(f"Target RPM: {TARGET_RPM}")
#         print(f"Successful: {successful}")
#         print(f"Failed: {failed}")
#         print(f"Rate limited (429): {rate_limited}")
#         print(f"Actual start-to-start RPM: {actual_rpm:.2f}")
#         print(f"Total elapsed time: {total_elapsed:.2f}s")
#         print("===================================\n")


# if __name__ == "__main__":
#     asyncio.run(test_rpm())




# import asyncio
# import time

# import httpx

# from app.core.config import settings


# # ==========================================
# # TEST CONFIGURATION
# # ==========================================

# TEST_DURATION_SECONDS = 20
# MAX_REQUESTS = 30
# MAX_CONCURRENCY = 10

# INTERVAL = 60 / TARGET_RPM

# QUERY_PARAMS = {
#     "query": "2 BHK flat tour Nizampet Hyderabad",
#     "limit": 10,
#     "page": 1,
#     "type": "video",
#     "gl": "IN",
#     "hl": "en",
# }


# # ==========================================
# # MAIN TEST
# # ==========================================

# async def run_test():

#     if settings.scrappa_api_key is None:
#         raise RuntimeError("SCRAPPA_API_KEY is missing")

#     stop_event = asyncio.Event()

#     request_start_times = []
#     results = []
#     active_tasks = set()

#     successful = 0
#     failed = 0
#     rate_limited = 0
#     total_credits = 0

#     test_start = time.perf_counter()
#     next_start = test_start

#     headers = {
#         "X-API-KEY": settings.scrappa_api_key.get_secret_value(),
#         "Accept": "application/json",
#     }

#     async with httpx.AsyncClient(
#         base_url=settings.scrappa_base_url,
#         headers=headers,
#         timeout=settings.request_timeout,
#     ) as client:

#         print("\n========== SCRAPPA RPM TEST ==========")
#         print(f"Target RPM: {TARGET_RPM}")
#         print(f"Total requests: {TOTAL_REQUESTS}")
#         print(f"Target interval: {INTERVAL:.3f}s")
#         print(f"Max concurrency: {MAX_CONCURRENCY}")
#         print("Mode: Concurrent + Rate Controlled")
#         print("======================================\n")

#         # ----------------------------------
#         # SEND ONE REQUEST
#         # ----------------------------------

#         async def send_request(request_no):

#             nonlocal successful
#             nonlocal failed
#             nonlocal rate_limited
#             nonlocal total_credits

#             start = time.perf_counter()
#             request_start_times.append(start)

#             try:

#                 response = await client.get(
#                     "/youtube/search",
#                     params=QUERY_PARAMS,
#                 )

#                 elapsed = time.perf_counter() - start

#                 status = response.status_code
#                 credits = response.headers.get(
#                     "X-Credits-Charged"
#                 )
#                 retry_after = response.headers.get(
#                     "Retry-After"
#                 )

#                 results.append(status)

#                 if credits is not None:
#                     try:
#                         total_credits += int(credits)
#                     except ValueError:
#                         pass

#                 print(
#                     f"Request {request_no:02d} | "
#                     f"Status: {status} | "
#                     f"Credits: {credits} | "
#                     f"Retry-After: {retry_after} | "
#                     f"Time: {elapsed:.2f}s"
#                 )

#                 if status == 200:

#                     successful += 1

#                 elif status == 429:

#                     rate_limited += 1

#                     print("\n========== 429 DETECTED ==========")
#                     print("Response body:", response.text)

#                     print("\nRate-limit related headers:")

#                     for header in (
#                         "Retry-After",
#                         "X-RateLimit-Limit",
#                         "X-RateLimit-Remaining",
#                         "X-RateLimit-Reset",
#                         "X-Credits-Charged",
#                     ):
#                         print(
#                             f"{header}: "
#                             f"{response.headers.get(header)}"
#                         )

#                     print("\nStopping new requests.")
#                     stop_event.set()

#                 else:

#                     failed += 1

#                     print("Response:", response.text[:500])

#             except httpx.RequestError as error:

#                 failed += 1
#                 results.append("ERROR")

#                 print(
#                     f"Request {request_no:02d} | "
#                     f"Network error: {error}"
#                 )

#             except Exception as error:

#                 failed += 1
#                 results.append("ERROR")

#                 print(
#                     f"Request {request_no:02d} | "
#                     f"Unexpected error: {error}"
#                 )

#         # ----------------------------------
#         # REQUEST SCHEDULER
#         # ----------------------------------

#         for i in range(1, TOTAL_REQUESTS + 1):

#             if stop_event.is_set():
#                 break

#             # Enforce maximum concurrent requests.
#             if len(active_tasks) >= MAX_CONCURRENCY:

#                 done, pending = await asyncio.wait(
#                     active_tasks,
#                     return_when=asyncio.FIRST_COMPLETED,
#                 )

#                 active_tasks = set(pending)

#                 await asyncio.gather(*done)

#             if stop_event.is_set():
#                 break

#             # Maintain the target interval between starts.
#             wait = next_start - time.perf_counter()

#             if wait > 0:
#                 await asyncio.sleep(wait)

#             if stop_event.is_set():
#                 break

#             # Start the next request.
#             task = asyncio.create_task(
#                 send_request(i)
#             )

#             active_tasks.add(task)

#             next_start = time.perf_counter() + INTERVAL

#         # Wait for all already-running requests.
#         if active_tasks:
#             await asyncio.gather(*active_tasks)

#     # ======================================
#     # FINAL SUMMARY
#     # ======================================

#     total_elapsed = time.perf_counter() - test_start

#     actual_rpm = 0

#     if len(request_start_times) > 1:

#         start_span = (
#             request_start_times[-1]
#             - request_start_times[0]
#         )

#         if start_span > 0:
#             actual_rpm = (
#                 (len(request_start_times) - 1)
#                 / start_span
#             ) * 60

#     throughput_rpm = (
#         len(results) / total_elapsed * 60
#         if total_elapsed > 0
#         else 0
#     )

#     print("\n========== FINAL TEST SUMMARY ==========")

#     print(f"Target RPM: {TARGET_RPM}")
#     print(f"Max concurrency: {MAX_CONCURRENCY}")

#     print(f"Requests started: {len(request_start_times)}")
#     print(f"Requests completed: {len(results)}")

#     print(f"Successful: {successful}")
#     print(f"Failed: {failed}")
#     print(f"429 errors: {rate_limited}")

#     print(f"Total credits charged: {total_credits}")

#     print(f"Actual start RPM: {actual_rpm:.2f}")
#     print(f"Completed throughput RPM: {throughput_rpm:.2f}")

#     print(f"Total elapsed time: {total_elapsed:.2f}s")

#     print("========================================\n")


# if __name__ == "__main__":
#     asyncio.run(run_test())



# import asyncio
# import time

# import httpx

# from app.core.config import settings


# # ==========================================
# # TEST CONFIGURATION
# # ==========================================
# TARGET_RPS = 10
# TEST_DURATION_SECONDS = 10
# # MAX_CONCURRENCY = 10

# TOTAL_REQUESTS = TARGET_RPS * TEST_DURATION_SECONDS
# REQUEST_INTERVAL = 1 / TARGET_RPS

# QUERY_PARAMS = {
#     "query": "2 BHK flat tour Nizampet Hyderabad",
#     "limit": 20,
#    "type": "video",
#     "gl": "IN",
#     "hl": "en",
# }


# async def run_test():

#     if settings.scrappa_api_key is None:
#         raise RuntimeError("SCRAPPA_API_KEY is missing")

#     headers = {
#         "X-API-KEY": settings.scrappa_api_key.get_secret_value(),
#         "Accept": "application/json",
#     }

#     stop_event = asyncio.Event()

#     request_start_times = []
#     results = []
#     active_tasks = set()

#     successful = 0
#     failed = 0
#     rate_limited = 0
#     total_credits = 0

#     async with httpx.AsyncClient(
#         base_url=settings.scrappa_base_url,
#         headers=headers,
        
#     ) as client:

#         test_start = time.perf_counter()
#         next_start = test_start

#         print("\n========== SCRAPPA RPS TEST ==========")
#         print(f"Target RPS: {TARGET_RPS}")
#         print(f"Test duration: {TEST_DURATION_SECONDS}s")
#         print(f"Total requests planned: {TOTAL_REQUESTS}")
#         print(f"Request interval: {REQUEST_INTERVAL:.3f}s")
#         # print(f"Maximum concurrency: {MAX_CONCURRENCY}")
#         print("Mode: Rate-controlled + Concurrent")
#         print("Stop condition: First HTTP 429")
#         print("======================================\n")

#         async def send_request(request_no):

#             nonlocal successful, failed
#             nonlocal rate_limited, total_credits

#             start = time.perf_counter()
#             request_start_times.append(start)

#             try:
#                 response = await client.get(
#                     "/youtube/search",
#                     params=QUERY_PARAMS,
#                 )

#                 elapsed = time.perf_counter() - start
#                 status = response.status_code

#                 credits = response.headers.get("X-Credits-Charged")
#                 retry_after = response.headers.get("Retry-After")

#                 results.append(status)

#                 if credits is not None:
#                     try:
#                         total_credits += int(credits)
#                     except ValueError:
#                         pass

#                 start_gap = (
#                     request_start_times[-1] - request_start_times[-2]
#                     if len(request_start_times) > 1
#                     else 0
#                 )

#                 print(
#                     f"Request {request_no:02d} | "
#                     f"Status: {status} | "
#                     f"Credits: {credits} | "
#                     f"Retry-After: {retry_after} | "
#                     f"Time: {elapsed:.2f}s | "
#                     f"Start gap: {start_gap:.2f}s"
#                 )

#                 if status == 200:
#                     successful += 1

#                 elif status == 429:
#                     rate_limited += 1

#                     print("\n========== HTTP 429 DETECTED ==========")
#                     print("Response body:", response.text)

#                     for header in (
#                         "Retry-After",
#                         "X-RateLimit-Limit",
#                         "X-RateLimit-Remaining",
#                         "X-RateLimit-Reset",
#                         "X-Credits-Charged",
#                     ):
#                         print(
#                             f"{header}: {response.headers.get(header)}"
#                         )

#                     print("Stopping new requests.")
#                     stop_event.set()

#                 else:
#                     failed += 1
#                     print("Response:", response.text[:500])

#             except httpx.RequestError as error:
#                 failed += 1
#                 results.append("ERROR")
#                 print(f"Request {request_no:02d} | Network error: {error}")

#             except Exception as error:
#                 failed += 1
#                 results.append("ERROR")
#                 print(f"Request {request_no:02d} | Unexpected error: {error}")

#         # ======================================
#         # RATE-CONTROLLED REQUEST DISPATCHER
#         # ======================================

#         for request_no in range(1, TOTAL_REQUESTS + 1):

#             if stop_event.is_set():
#                 break

#             # Remove completed tasks from the active set.
#             completed = {
#                 task for task in active_tasks if task.done()
#             }

#             if completed:
#                 await asyncio.gather(*completed)
#                 active_tasks.difference_update(completed)

#             # Respect maximum in-flight requests.
#             # while len(active_tasks) >= MAX_CONCURRENCY:

#             #     if stop_event.is_set():
#             #         break

#             #     done, pending = await asyncio.wait(
#             #         active_tasks,
#             #         return_when=asyncio.FIRST_COMPLETED,
#             #     )

#             #     await asyncio.gather(*done)
#             #     active_tasks = set(pending)

#             #     # Do not send catch-up bursts if a slot becomes
#             #     # available later than the scheduled start.
#             #     if time.perf_counter() > next_start:
#             #         next_start = time.perf_counter()

#             if stop_event.is_set():
#                 break

#             # Wait until the next scheduled request start.
#             wait_time = next_start - time.perf_counter()

#             if wait_time > 0:
#                 try:
#                     await asyncio.wait_for(
#                         stop_event.wait(),
#                         timeout=wait_time,
#                     )
#                 except asyncio.TimeoutError:
#                     pass

#             if stop_event.is_set():
#                 break

#             # If delayed, reset the schedule instead of
#             # sending multiple requests together.
#             now = time.perf_counter()

#             if now > next_start:
#                 next_start = now

#             task = asyncio.create_task(
#                 send_request(request_no)
#             )

#             active_tasks.add(task)

#             next_start += REQUEST_INTERVAL

#         # Wait for requests already in flight.
#         if active_tasks:
#             await asyncio.gather(*active_tasks)

#     # ======================================
#     # FINAL SUMMARY
#     # ======================================

#     total_elapsed = time.perf_counter() - test_start
#     request_count = len(request_start_times)

#     actual_rps = 0

#     if request_count > 1:
#         start_span = (
#             max(request_start_times) - min(request_start_times)
#         )

#         if start_span > 0:
#             actual_rps = (request_count - 1) / start_span

#     print("\n========== FINAL RPS SUMMARY ==========")

#     print(f"Target RPS: {TARGET_RPS}")
#     # print(f"Maximum concurrency: {MAX_CONCURRENCY}")

#     print(f"Requests started: {request_count}")
#     print(f"Requests completed: {len(results)}")

#     print(f"Successful (200): {successful}")
#     print(f"Failed: {failed}")
#     print(f"Rate limited (429): {rate_limited}")

#     print(f"Total credits charged: {total_credits}")
#     print(f"Actual start-to-start RPS: {actual_rps:.2f}")

#     print(f"Total elapsed including drain: {total_elapsed:.2f}s")

#     print("=======================================\n")


# if __name__ == "__main__":
#     asyncio.run(run_test())

import asyncio
import time

import httpx

from app.core.config import settings


# ==========================================
# TEST CONFIGURATION
# ==========================================

TARGET_RPS = 1
TEST_DURATION_SECONDS = 1

TOTAL_REQUESTS = TARGET_RPS * TEST_DURATION_SECONDS
REQUEST_INTERVAL = 1 / TARGET_RPS

QUERY_PARAMS = {
    "query": "2 BHK flat tour Nizampet Hyderabad",
    "limit": 20,
    "type": "video",
    "gl": "IN",
    "hl": "en",
}


async def run_test():

    if settings.scrappa_api_key is None:
        raise RuntimeError("SCRAPPA_API_KEY is missing")

    headers = {
        "X-API-KEY": settings.scrappa_api_key.get_secret_value(),
        "Accept": "application/json",
    }

    stop_event = asyncio.Event()

    # Timing measurements
    dispatch_times = []
    coroutine_start_times = []

    results = []
    tasks = set()

    successful = 0
    failed = 0
    rate_limited = 0
    total_credits = 0

    async with httpx.AsyncClient(
        base_url=settings.scrappa_base_url,
        headers=headers,
        timeout=settings.request_timeout,
    ) as client:

        test_start = time.perf_counter()
        next_start = test_start

        print("\n========== SCRAPPA RPS TEST ==========")
        print(f"Target RPS: {TARGET_RPS}")
        print(f"Test duration: {TEST_DURATION_SECONDS}s")
        print(f"Total requests planned: {TOTAL_REQUESTS}")
        print(f"Request interval: {REQUEST_INTERVAL:.4f}s")
        print("Mode: Rate-controlled + Natural concurrency")
        print("Stop condition: First HTTP 429")
        print("======================================\n")

        # ======================================
        # SEND ONE REQUEST
        # ======================================

        async def send_request(request_no):

            nonlocal successful, failed
            nonlocal rate_limited, total_credits

            # Actual coroutine start time
            start = time.perf_counter()
            coroutine_start_times.append(start)

            try:
                response = await client.get(
                    "/youtube/search",
                    params=QUERY_PARAMS,
                )

                elapsed = time.perf_counter() - start
                status = response.status_code

                credits = response.headers.get("X-Credits-Charged")
                retry_after = response.headers.get("Retry-After")

                results.append(status)

                if credits is not None:
                    try:
                        total_credits += int(credits)
                    except ValueError:
                        pass

                print(
                    f"Request {request_no:02d} | "
                    f"Status: {status} | "
                    f"Credits: {credits} | "
                    f"Retry-After: {retry_after} | "
                    f"Time: {elapsed:.2f}s"
                )

                if status == 200:
                    successful += 1

                elif status == 429:
                    rate_limited += 1

                    print("\n========== HTTP 429 DETECTED ==========")
                    print("Response body:", response.text)

                    for header in (
                        "Retry-After",
                        "X-RateLimit-Limit",
                        "X-RateLimit-Remaining",
                        "X-RateLimit-Reset",
                        "X-Credits-Charged",
                    ):
                        print(
                            f"{header}: {response.headers.get(header)}"
                        )

                    print("Stopping new requests.")
                    stop_event.set()

                else:
                    failed += 1
                    print("Response:", response.text[:500])

            except httpx.RequestError as error:
                failed += 1
                results.append("ERROR")

                print(
                    f"Request {request_no:02d} | "
                    f"Network error: {error}"
                )

            except Exception as error:
                failed += 1
                results.append("ERROR")

                print(
                    f"Request {request_no:02d} | "
                    f"Unexpected error: {error}"
                )

        # ======================================
        # RATE-CONTROLLED DISPATCHER
        # ======================================

        for request_no in range(1, TOTAL_REQUESTS + 1):

            if stop_event.is_set():
                break

            # Wait until the next scheduled start.
            wait_time = next_start - time.perf_counter()

            if wait_time > 0:
                try:
                    await asyncio.wait_for(
                        stop_event.wait(),
                        timeout=wait_time,
                    )
                except asyncio.TimeoutError:
                    pass

            if stop_event.is_set():
                break

            # Avoid catch-up bursts if dispatcher is delayed.
            now = time.perf_counter()

            if now > next_start:
                next_start = now

            # Record when dispatcher schedules this request.
            dispatch_times.append(time.perf_counter())

            # Start request without waiting for its response.
            task = asyncio.create_task(
                send_request(request_no)
            )

            tasks.add(task)

            next_start += REQUEST_INTERVAL

        # Wait for all requests already in flight.
        if tasks:
            await asyncio.gather(*tasks)

    # ======================================
    # FINAL SUMMARY
    # ======================================

    total_elapsed = time.perf_counter() - test_start

    def calculate_rps(timestamps):

        if len(timestamps) < 2:
            return 0

        span = max(timestamps) - min(timestamps)

        if span <= 0:
            return 0

        return (len(timestamps) - 1) / span

    dispatch_rps = calculate_rps(dispatch_times)

    actual_rps = calculate_rps(coroutine_start_times)

    print("\n========== FINAL RPS SUMMARY ==========")

    print(f"Target RPS: {TARGET_RPS}")
    print(f"Requests started: {len(coroutine_start_times)}")
    print(f"Requests completed: {len(results)}")

    print(f"Successful (200): {successful}")
    print(f"Failed: {failed}")
    print(f"Rate limited (429): {rate_limited}")

    print(f"Total credits charged: {total_credits}")

    print(f"Actual dispatcher RPS: {dispatch_rps:.2f}")
    print(f"Actual coroutine start RPS: {actual_rps:.2f}")

    print(f"Total elapsed including drain: {total_elapsed:.2f}s")

    print("=======================================\n")


if __name__ == "__main__":
    asyncio.run(run_test())
