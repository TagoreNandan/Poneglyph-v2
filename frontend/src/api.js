import axios from 'axios';
import archive from './archive/archive.json';

const baseUrl = import.meta.env.VITE_API_URL || 'https://poneglyph-v2-production.up.railway.app';
const API_BASE = `${baseUrl}/api`;

// Archived reports bundled with the site (snapshot of /api/history and
// /api/report/:id for the seeded reports). Used whenever the backend can't be
// reached, e.g. while a free-tier host is asleep, so the site never shows an
// empty archive.
const ARCHIVE_PREFIX = 'archive-';
export const isArchiveId = (id) => typeof id === 'string' && id.startsWith(ARCHIVE_PREFIX);

let apiReachable = true;
export const isApiReachable = () => apiReachable;

const isNetworkFailure = (err) => !err.response; // timeout, DNS, CORS, host down

// Turn an axios error into a message people can act on.
export const describeApiError = (err, fallback) => {
  if (isNetworkFailure(err)) {
    return 'The live research engine is offline or waking up. Archived reports are still available; try a new search again in a minute.';
  }
  const detail = err.response?.data?.detail;
  if (typeof detail === 'string' && detail) return detail;
  return fallback;
};

export const fetchHistory = async () => {
  try {
    const res = await axios.get(`${API_BASE}/history`, { timeout: 15000 });
    apiReachable = true;
    return res.data;
  } catch (err) {
    if (!isNetworkFailure(err)) throw err;
    apiReachable = false;
    return archive.history;
  }
};

export const fetchReport = async (id) => {
  if (isArchiveId(id)) {
    const report = archive.reports[id];
    if (!report) throw new Error(`Archived report ${id} not found`);
    return report;
  }
  const res = await axios.get(`${API_BASE}/report/${id}`, { timeout: 20000 });
  apiReachable = true;
  return res.data;
};

export const generateResearch = async (query, bypass_ambiguity = false) => {
  // A full report takes 30-90 s; allow for a cold start on top.
  const res = await axios.post(`${API_BASE}/research`, { query, bypass_ambiguity }, { timeout: 240000 });
  apiReachable = true;
  return res.data;
};

export const sendChat = async (report, question, history) => {
  const res = await axios.post(`${API_BASE}/chat`, {
    report, question, history
  }, { timeout: 120000 });
  return res.data;
};

export const downloadPDF = async (report, insights, chatHistory, showCitations = false) => {
  const res = await axios.post(`${API_BASE}/pdf`, {
    report,
    insights,
    chat_history: chatHistory,
    show_citations: showCitations
  }, { responseType: 'blob', timeout: 120000 });
  const url = window.URL.createObjectURL(new Blob([res.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', 'research_report.pdf');
  document.body.appendChild(link);
  link.click();
  link.remove();
};

export const deleteReportApi = async (id) => {
  if (isArchiveId(id)) {
    throw new Error('Archived reports cannot be deleted.');
  }
  const res = await axios.delete(`${API_BASE}/report/${id}`);
  return res.data;
};
