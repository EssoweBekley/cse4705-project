import os
import time
import requests

# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "https://data.cityofnewyork.us/resource/i4gi-tjb9.csv"

# Warn before downloads estimated above this size.
WARNING_SIZE_MB = 500

# Number of rows requested per page for unlimited downloads.
UNLIMITED_PAGE_SIZE = 500_000

# Number of times to retry a failed request.
MAX_RETRIES = 5

# Minimum seconds between in-stream progress updates.
PROGRESS_INTERVAL_SEC = 1.0


def _format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours}h {mins}m {secs}s"
    if mins:
        return f"{mins}m {secs}s"
    return f"{secs}s"


# ============================================================
# DOWNLOAD FUNCTION
# ============================================================

def fetch_nyc_traffic_data(
    limit=10_000,
    offset=0,
    start_date=None,
    end_date=None,
    save_path=None,
):
    """
    Download one chunk (or full paginated range) of NYC DOT Traffic Speeds data.
    """

    # --------------------------------------------------------
    # Validate input
    # --------------------------------------------------------

    if limit is not None and limit <= 0:
        raise ValueError("limit must be greater than 0, or None for unlimited.")

    if offset < 0:
        raise ValueError("offset cannot be negative.")

    # --------------------------------------------------------
    # Build date filters
    # --------------------------------------------------------

    where_clauses = []

    if start_date:
        formatted_start = (
            start_date if "T" in start_date else f"{start_date}T00:00:00"
        )
        where_clauses.append(f"data_as_of >= '{formatted_start}'")

    if end_date:
        formatted_end = end_date if "T" in end_date else f"{end_date}T23:59:59"
        where_clauses.append(f"data_as_of <= '{formatted_end}'")

    # --------------------------------------------------------
    # API parameters
    # --------------------------------------------------------

    params = {"$offset": offset}

    if where_clauses:
        params["$where"] = " AND ".join(where_clauses)

    # --------------------------------------------------------
    # Estimate download size
    # --------------------------------------------------------

    estimated_mb = None if limit is None else (limit / 10_000) * 4.36

    print("\n" + "=" * 60)
    print("NYC DOT TRAFFIC SPEEDS DOWNLOAD")
    print("=" * 60)

    rows_requested = "unlimited" if limit is None else f"{limit:,}"
    print(f"Rows requested : {rows_requested}")
    print(f"Starting offset: {offset:,}")
    estimated_size = "unknown" if estimated_mb is None else f"~{estimated_mb:,.1f} MB"
    print(f"Estimated size : {estimated_size}")

    if start_date:
        print(f"Start date     : {start_date}")

    if end_date:
        print(f"End date       : {end_date}")

    # --------------------------------------------------------
    # Large download warning
    # --------------------------------------------------------

    if estimated_mb is None or estimated_mb >= WARNING_SIZE_MB:
        print("\n" + "!" * 60)
        print(
            "WARNING: This download may be very large."
            if estimated_mb is None
            else f"WARNING: This download may be approximately {estimated_mb / 1024:.2f} GB."
        )
        print("\nConsider reducing 'limit'.")
        print("\nRecommended:")
        print("  limit=10_000     (~4 MB)")
        print("  limit=100_000    (~44 MB)")
        print("  limit=500_000    (~220 MB)")
        print("!" * 60)

        answer = input("\nContinue anyway? [y/N]: ").strip().lower()

        if answer != "y":
            print("\nDownload cancelled.")
            return None

    # --------------------------------------------------------
    # Generate filename
    # --------------------------------------------------------

    if save_path is None:
        data_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "data", "raw"
        )
        os.makedirs(data_dir, exist_ok=True)

        if start_date and end_date:
            clean_start = start_date.split("T")[0].replace("-", "")
            clean_end = end_date.split("T")[0].replace("-", "")
            filename = f"traffic_{clean_start}_{clean_end}.csv"
        else:
            filename = "_".join(
                [
                    "traffic",
                    f"offset{offset}",
                    f"limit{'unlimited' if limit is None else limit}",
                ]
            ) + ".csv"

        save_path = os.path.join(data_dir, filename)
    else:
        save_path = os.fspath(save_path)
        parent_dir = os.path.dirname(os.path.abspath(save_path))
        os.makedirs(parent_dir, exist_ok=True)

    # --------------------------------------------------------
    # Prevent accidental overwrite
    # --------------------------------------------------------

    if os.path.exists(save_path):
        print(f"\nFile already exists:")
        print(f"  {save_path}")
        answer = input("\nOverwrite it? [y/N]: ").strip().lower()

        if answer != "y":
            print("Download cancelled.")
            return None

    # --------------------------------------------------------
    # Download with retries
    # --------------------------------------------------------

    print(f"\nSaving to:")
    print(f"  {save_path}")
    print("\nStarting download...\n")

    # Force compressed transfer options to reduce wire overhead by 75%
    headers = {"Accept-Encoding": "gzip, deflate"}
    overall_start = time.monotonic()

    try:
        downloaded_bytes = 0
        total_rows_written = 0
        pages_fetched = 0

        with open(save_path, "wb") as file:
            page_offset = offset
            page_number = 0

            while True:
                page_limit = (
                    UNLIMITED_PAGE_SIZE if limit is None else limit
                )
                page_params = {
                    **params,
                    "$limit": page_limit,
                    "$offset": page_offset,
                    "$order": ":id",  # Forces backend index scanning, preventing hangs
                }

                print(
                    f"[Page {page_number + 1}] Requesting up to {page_limit:,} rows "
                    f"(offset={page_offset:,}, elapsed={_format_duration(time.monotonic() - overall_start)})..."
                )

                had_retry = False
                for attempt in range(1, MAX_RETRIES + 1):
                    attempt_start = time.monotonic()
                    try:
                        if attempt > 1:
                            print(
                                f"  -> Attempt {attempt}/{MAX_RETRIES} connecting to server..."
                            )
                        response = requests.get(
                            BASE_URL,
                            params=page_params,
                            headers=headers,
                            stream=True,
                            timeout=(10, 30),  # 10s to handshake, 30s to drop idle sockets
                        )
                        response.raise_for_status()
                        if had_retry:
                            print(
                                f"  -> Recovered on attempt {attempt}/{MAX_RETRIES}! "
                                f"Streaming page {page_number + 1}..."
                            )
                        break
                    except requests.RequestException as e:
                        had_retry = True
                        waited = time.monotonic() - attempt_start
                        print(
                            f"  [!] Request failed on attempt {attempt}/{MAX_RETRIES} "
                            f"after {waited:.1f}s: {e}"
                        )
                        if attempt == MAX_RETRIES:
                            print(
                                f"  [x] All {MAX_RETRIES} retry attempts exhausted on page {page_number + 1}."
                            )
                            raise
                        backoff_sec = min(5 * attempt, 20)
                        print(
                            f"  -> Waiting {backoff_sec}s before retry {attempt + 1}/{MAX_RETRIES} "
                            f"(total elapsed: {_format_duration(time.monotonic() - overall_start)})..."
                        )
                        time.sleep(backoff_sec)

                header_removed = False
                pending = b""
                page_data_bytes = 0
                page_rows = 0
                last_progress_time = time.monotonic()

                while True:
                    # Read one chunk with a live heartbeat if the server pauses
                    chunk_iter = response.iter_content(chunk_size=256 * 1024)
                    chunk = None
                    for c in chunk_iter:
                        chunk = c
                        break
                    else:
                        break

                    now = time.monotonic()
                    if now - last_progress_time >= PROGRESS_INTERVAL_SEC:
                        total_elapsed = _format_duration(now - overall_start)
                        print(
                            f"\r  Streaming page {page_number + 1}: "
                            f"{downloaded_bytes / (1024 * 1024):,.2f} MB data "
                            f"({total_rows_written:,} rows) | elapsed {total_elapsed}",
                            end="",
                            flush=True,
                        )
                        last_progress_time = now

                    if not chunk:
                        continue

                    pending += chunk
                    if not header_removed:
                        newline = pending.find(b"\n")
                        if newline == -1:
                            continue

                        header = pending[: newline + 1]
                        pending = pending[newline + 1 :]

                        if page_number == 0:
                            file.write(header)
                        header_removed = True

                    if pending:
                        file.write(pending)
                        new_rows = pending.count(b"\n")
                        page_data_bytes += len(pending)
                        downloaded_bytes += len(pending)
                        page_rows += new_rows
                        total_rows_written += new_rows
                        pending = b""

                total_elapsed = _format_duration(time.monotonic() - overall_start)
                print(
                    f"\r  Finished page {page_number + 1}: "
                    f"+{page_data_bytes / (1024 * 1024):,.2f} MB ({page_rows:,} rows) | "
                    f"Total: {downloaded_bytes / (1024 * 1024):,.2f} MB ({total_rows_written:,} rows) | "
                    f"elapsed {total_elapsed}"
                )

                # Socrata returns only the header row when an offset runs out of data records
                if page_data_bytes == 0:
                    if page_number == 0:
                        print("  [!] No data rows returned for the requested query/date range.")
                    else:
                        print("  -> Reached end of dataset (0 additional rows).")
                    break

                pages_fetched += 1

                if limit is not None:
                    break

                page_number += 1
                page_offset += page_limit

        final_elapsed = _format_duration(time.monotonic() - overall_start)
        actual_size_mb = os.path.getsize(save_path) / (1024 * 1024)
        print("\n" + "=" * 60)
        print("DOWNLOAD COMPLETE")
        print("=" * 60)
        print(f"Pages fetched  : {pages_fetched}")
        print(f"Rows written   : {total_rows_written:,}")
        print(f"Data written   : {downloaded_bytes / (1024 * 1024):,.2f} MB")
        print(f"File size      : {actual_size_mb:,.2f} MB (includes CSV header)")
        print(f"Total elapsed  : {final_elapsed}")
        print(f"Saved to       : {save_path}")
        return save_path

    except Exception as e:
        elapsed_so_far = _format_duration(time.monotonic() - overall_start)
        print(f"\n[ERROR] Download aborted after {elapsed_so_far}:\n{e}")
        return None


if __name__ == "__main__":
    # fetch_nyc_traffic_data(
    #     limit=100_000,
    #     offset=0,
    #     start_date="2025-04-01",
    #     end_date="2025-05-15",
    # )
    # fetch_nyc_traffic_data(
    #     limit=None,
    #     offset=0,
    #     start_date="2025-05-16",
    #     end_date="2025-06-30"
    # )
    fetch_nyc_traffic_data(
            limit=None,
            offset=0,
            start_date="2025-04-01",
            end_date="2025-06-30"
        )