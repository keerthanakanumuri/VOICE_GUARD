import client from './client';

export const analyzeCall = (callId, transcript) =>
  client.post('/analyze', { call_id: callId, transcript });

export const getAuditRecords = (limit = 20, offset = 0) =>
  client.get(`/audit?limit=${limit}&offset=${offset}`);

export const getAuditRecord = (callId) =>
  client.get(`/audit/${encodeURIComponent(callId)}`);

export const getMetrics = () =>
  client.get('/metrics');
