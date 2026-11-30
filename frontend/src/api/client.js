// CineCut AI API Client

const BASE_URL = '';

export async function fetchVoices() {
  const res = await fetch(`${BASE_URL}/api/voices`);
  if (!res.ok) throw new Error('Failed to fetch neural voices');
  return res.json();
}

export async function fetchProjects() {
  const res = await fetch(`${BASE_URL}/api/projects`);
  if (!res.ok) throw new Error('Failed to list projects');
  return res.json();
}

export async function createProject(payload) {
  const res = await fetch(`${BASE_URL}/api/projects`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Failed to create project');
  return res.json();
}

export async function getProject(projectId) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}`);
  if (!res.ok) throw new Error('Failed to get project');
  return res.json();
}

export async function uploadMedia(projectId, videoFile, srtFile) {
  const formData = new FormData();
  if (videoFile) formData.append('video', videoFile);
  if (srtFile) formData.append('srt', srtFile);

  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/upload-media`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error('Failed to upload media files');
  return res.json();
}

export async function triggerAnalysis(projectId) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/analyze`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to trigger analysis');
  return res.json();
}

export async function fetchScenes(projectId) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/scenes`);
  if (!res.ok) throw new Error('Failed to fetch scenes');
  return res.json();
}

export async function generateMasterScript(projectId) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/generate-master-script`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to generate master recap script');
  return res.json();
}

export async function fetchMasterBeats(projectId) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/master-beats`);
  if (!res.ok) throw new Error('Failed to fetch master beats');
  return res.json();
}

export async function trimScript(projectId, durationMinutes) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/trim-script`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ duration_minutes: durationMinutes }),
  });
  if (!res.ok) throw new Error('Failed to trim script');
  return res.json();
}

export async function fetchWorkingBeats(projectId) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/working-beats`);
  if (!res.ok) throw new Error('Failed to fetch working beats');
  return res.json();
}

export async function updateWorkingBeats(projectId, beats) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/working-beats`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ beats }),
  });
  if (!res.ok) throw new Error('Failed to update working beats');
  return res.json();
}

export async function triggerRender(projectId, payload) {
  const res = await fetch(`${BASE_URL}/api/projects/${projectId}/render`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Failed to initiate video rendering');
  return res.json();
}

export async function pollJob(jobId, onProgress, intervalMs = 1200) {
  return new Promise((resolve, reject) => {
    const timer = setInterval(async () => {
      try {
        const res = await fetch(`${BASE_URL}/api/jobs/${jobId}`);
        if (!res.ok) throw new Error('Failed to query job status');
        const data = await res.json();

        if (onProgress) {
          onProgress(data);
        }

        if (data.status === 'completed') {
          clearInterval(timer);
          resolve(data);
        } else if (data.status === 'failed') {
          clearInterval(timer);
          reject(new Error(data.error || data.message || 'Job failed'));
        }
      } catch (err) {
        clearInterval(timer);
        reject(err);
      }
    }, intervalMs);
  });
}
