import { apiClient, useApi } from '@/src/lib/api';
import { useEffect, useState } from 'react';
import { Upload, FileText, CheckCircle, XCircle } from 'lucide-react';

/**
 * Example component demonstrating API integration
 * Shows how to:
 * - Check backend health
 * - Fetch data from API
 * - Upload files
 * - Handle loading and error states
 */
export function ApiExample() {
  const [backendStatus, setBackendStatus] = useState<'checking' | 'online' | 'offline'>('checking');
  const [uploadStatus, setUploadStatus] = useState<string>('');

  // Fetch documents using the useApi hook
  const { data: documentsData, loading, error } = useApi(
    () => apiClient.getDocuments(),
    []
  );

  // Fetch analytics data
  const { data: analyticsData } = useApi(
    () => apiClient.getAnalytics(),
    []
  );

  // Check backend health on mount
  useEffect(() => {
    const checkHealth = async () => {
      const response = await apiClient.healthCheck();
      if (response.error) {
        setBackendStatus('offline');
      } else {
        setBackendStatus('online');
      }
    };
    checkHealth();
  }, []);

  // Handle file upload
  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploadStatus('Uploading...');
    const response = await apiClient.uploadDocument(file);

    if (response.error) {
      setUploadStatus(`Error: ${response.error}`);
    } else {
      setUploadStatus('Upload successful!');
    }

    // Clear status after 3 seconds
    setTimeout(() => setUploadStatus(''), 3000);
  };

  return (
    <div className="p-6 space-y-6">
      {/* Backend Status */}
      <div className="glass-panel p-4 border border-white/10 rounded-lg">
        <h3 className="text-lg font-semibold mb-2 flex items-center gap-2">
          Backend Status
          {backendStatus === 'online' && (
            <CheckCircle className="w-5 h-5 text-green-500" />
          )}
          {backendStatus === 'offline' && (
            <XCircle className="w-5 h-5 text-red-500" />
          )}
        </h3>
        <p className="text-sm text-slate-400">
          {backendStatus === 'checking' && 'Checking connection...'}
          {backendStatus === 'online' && 'Connected to backend API'}
          {backendStatus === 'offline' && 'Unable to connect to backend. Make sure it\'s running on port 8000'}
        </p>
      </div>

      {/* Analytics */}
      {analyticsData && (
        <div className="glass-panel p-4 border border-white/10 rounded-lg">
          <h3 className="text-lg font-semibold mb-4">Analytics</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-2xl font-bold text-sky-400">
                {analyticsData.metrics.total_documents}
              </p>
              <p className="text-xs text-slate-400">Total Documents</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-green-400">
                {analyticsData.metrics.processed_today}
              </p>
              <p className="text-xs text-slate-400">Processed Today</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-purple-400">
                {analyticsData.metrics.active_users}
              </p>
              <p className="text-xs text-slate-400">Active Users</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-amber-400">
                {analyticsData.metrics.success_rate}%
              </p>
              <p className="text-xs text-slate-400">Success Rate</p>
            </div>
          </div>
        </div>
      )}

      {/* File Upload */}
      <div className="glass-panel p-4 border border-white/10 rounded-lg">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <Upload className="w-5 h-5" />
          Upload Document
        </h3>
        <input
          type="file"
          onChange={handleFileUpload}
          className="block w-full text-sm text-slate-400
            file:mr-4 file:py-2 file:px-4
            file:rounded-lg file:border-0
            file:text-sm file:font-semibold
            file:bg-sky-500/20 file:text-sky-400
            hover:file:bg-sky-500/30 file:cursor-pointer
            cursor-pointer"
        />
        {uploadStatus && (
          <p className="mt-2 text-sm text-slate-400">{uploadStatus}</p>
        )}
      </div>

      {/* Documents List */}
      <div className="glass-panel p-4 border border-white/10 rounded-lg">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <FileText className="w-5 h-5" />
          Documents
        </h3>
        
        {loading && <p className="text-slate-400">Loading documents...</p>}
        
        {error && (
          <p className="text-red-400">Error loading documents: {error}</p>
        )}
        
        {documentsData && (
          <div>
            <p className="text-sm text-slate-400 mb-4">
              Total: {documentsData.total} documents
            </p>
            {documentsData.documents.length === 0 ? (
              <p className="text-slate-500 text-sm">No documents yet. Upload your first document above!</p>
            ) : (
              <div className="space-y-2">
                {documentsData.documents.map((doc) => (
                  <div
                    key={doc.id}
                    className="p-3 bg-white/5 rounded-lg border border-white/5"
                  >
                    <p className="font-medium">{doc.name}</p>
                    <p className="text-xs text-slate-400">{doc.type}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
