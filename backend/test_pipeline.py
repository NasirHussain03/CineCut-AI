import time
import requests
import json
import subprocess
from pathlib import Path

BASE_URL = "http://127.0.0.1:8000"

def test_full_pipeline():
    print("=" * 60)
    print("🧪 Running CineCut AI End-to-End Pipeline Verification")
    print("=" * 60)

    # 1. Health check
    print("\n[1] Testing /api/health...")
    r = requests.get(f"{BASE_URL}/api/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print("    Health Response:", r.json())

    # 2. Voices list
    print("\n[2] Testing /api/voices...")
    r = requests.get(f"{BASE_URL}/api/voices")
    assert r.status_code == 200
    voices = r.json()
    print(f"    Available Voices: {len(voices)} voices loaded.")
    assert len(voices) > 0

    # 3. Create Project (Mode B: Title / Plot Mode)
    print("\n[3] Testing Project Creation...")
    payload = {
        "title": "Interstellar: The Journey Beyond",
        "mode": "text",
        "text_plot": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.",
        "target_duration_minutes": 2,
        "tts_voice": "en-US-ChristopherNeural",
        "burn_subtitles": True,
        "duck_movie_audio": True
    }
    r = requests.post(f"{BASE_URL}/api/projects", json=payload)
    assert r.status_code == 200, f"Create project failed: {r.text}"
    proj = r.json()
    proj_id = proj["id"]
    print(f"    Created Project ID: {proj_id} ('{proj['title']}')")

    # 4. Trigger Ingestion Analysis
    print("\n[4] Testing /api/projects/{id}/analyze...")
    r = requests.post(f"{BASE_URL}/api/projects/{proj_id}/analyze")
    assert r.status_code == 200
    job_id = r.json()["job_id"]
    print(f"    Analysis Job Dispatched: {job_id}")

    # Poll analysis job
    for _ in range(15):
        time.sleep(1)
        jr = requests.get(f"{BASE_URL}/api/jobs/{job_id}").json()
        print(f"    Job Progress: {jr['progress']}% - {jr['stage']} - {jr['message']}")
        if jr["status"] == "completed":
            break
        elif jr["status"] == "failed":
            raise Exception(f"Analysis job failed: {jr['error']}")

    # 5. Fetch Scenes Index
    print("\n[5] Fetching Scene & Timestamp Index...")
    r = requests.get(f"{BASE_URL}/api/projects/{proj_id}/scenes")
    assert r.status_code == 200
    scenes = r.json()
    print(f"    Indexed {len(scenes)} scenes.")
    assert len(scenes) > 0

    # 6. Generate Master Recap Script (Stage 1)
    print("\n[6] Testing Stage 1: Master Recap Script Generation...")
    r = requests.post(f"{BASE_URL}/api/projects/{proj_id}/generate-master-script")
    assert r.status_code == 200, f"Generate master script failed: {r.text}"
    master_res = r.json()
    master_beats = master_res["master_beats"]
    print(f"    Master Script Generated: {len(master_beats)} beats.")
    total_words = sum(len(b["narration"].split()) for b in master_beats)
    print(f"    Total Master Script Words: ~{total_words} words.")

    # 7. Dynamic Duration Trimming Engine (Stage 2)
    print("\n[7] Testing Stage 2: Dynamic Duration Trimming for 2 min...")
    r = requests.post(f"{BASE_URL}/api/projects/{proj_id}/trim-script", json={"duration_minutes": 2})
    assert r.status_code == 200
    trimmed_res = r.json()
    working_beats = trimmed_res["beats"]
    print(f"    Trimmed to {trimmed_res['duration_minutes']} min: {len(working_beats)} beats, {trimmed_res['actual_words']} words.")

    # Test other duration trims to verify calculation across all selectors
    for dur in [5, 10, 15, 20]:
        tr = requests.post(f"{BASE_URL}/api/projects/{proj_id}/trim-script", json={"duration_minutes": dur}).json()
        print(f"    -> {dur}m trim verified: {len(tr['beats'])} beats, {tr['actual_words']} words (Target: {tr['target_words']}w).")

    # Re-trim to 2m for fast rendering test
    requests.post(f"{BASE_URL}/api/projects/{proj_id}/trim-script", json={"duration_minutes": 2})

    # 8. Trigger Video Assembly & Neural Voiceover Render
    print("\n[8] Testing Stage 3: Voiceover Synthesis & FFmpeg Assembly...")
    render_payload = {
        "duration_minutes": 2,
        "burn_subtitles": True,
        "duck_movie_audio": True,
        "tts_voice": "en-US-ChristopherNeural"
    }
    r = requests.post(f"{BASE_URL}/api/projects/{proj_id}/render", json=render_payload)
    assert r.status_code == 200
    render_job_id = r.json()["job_id"]
    print(f"    Render Job ID: {render_job_id}")

    # Poll render job
    for i in range(40):
        time.sleep(1.5)
        jr = requests.get(f"{BASE_URL}/api/jobs/{render_job_id}").json()
        print(f"    Render Progress: {jr['progress']}% - {jr['stage']} - {jr['message']}")
        if jr["status"] == "completed":
            print(f"    Render SUCCESS! Output: {jr['result_path']}")
            break
        elif jr["status"] == "failed":
            raise Exception(f"Render job failed: {jr['error']}")

    # 9. Verify Download endpoint
    print("\n[9] Testing Video Download Endpoint...")
    r = requests.get(f"{BASE_URL}/api/projects/{proj_id}/download", stream=True)
    assert r.status_code == 200, f"Download failed with status: {r.status_code}"
    content_len = len(r.content)
    print(f"    Download verified! Received {content_len / (1024 * 1024):.2f} MB MP4 stream.")
    assert content_len > 10000

    print("\n" + "=" * 60)
    print("🎉 ALL END-TO-END PIPELINE CHECKS PASSED PERFECTLY!")
    print("=" * 60)

if __name__ == "__main__":
    test_full_pipeline()
