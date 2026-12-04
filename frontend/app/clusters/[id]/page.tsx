'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { getCluster, generateBrief, Cluster, Brief } from '@/lib/api';
import Link from 'next/link';
import Spinner from '@/components/Spinner';

export default function ClusterDetail() {
  const { id } = useParams();
  const [cluster, setCluster] = useState<Cluster | null>(null);
  const [loading, setLoading] = useState(true);
  const [brief, setBrief] = useState<Brief | null>(null);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    if (id) loadCluster();
  }, [id]);

  const loadCluster = async () => {
    setLoading(true);
    try {
      const data = await getCluster(Number(id));
      setCluster(data);
    } catch (error) {
      console.error('Failed to load cluster', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateBrief = async () => {
    setGenerating(true);
    try {
      const data = await generateBrief(Number(id));
      setBrief(data);
      loadCluster(); // refresh to get updated summary
    } catch (error) {
      console.error('Brief generation failed', error);
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <Spinner />;
  if (!cluster) return <div className="text-center py-16">Cluster not found</div>;

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 py-8">
        <Link href="/" className="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-6">
          ← Back to dashboard
        </Link>

        <div className="bg-white rounded-xl shadow-sm border p-6 mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">{cluster.topic}</h1>
          <div className="flex items-center gap-4 text-sm text-gray-500 mb-6">
            <span>🔥 Momentum: {Math.round(cluster.momentum)}%</span>
            <span>📄 {cluster.items.length} source items</span>
          </div>

          {cluster.summary && (
            <div className="bg-blue-50 border border-blue-100 rounded-lg p-4 mb-6">
              <h2 className="font-semibold text-gray-900 mb-2">Summary</h2>
              <p className="text-gray-700">{cluster.summary}</p>
            </div>
          )}

          <button
            onClick={handleGenerateBrief}
            disabled={generating}
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 disabled:opacity-50 transition"
          >
            {generating ? 'Generating...' : '✨ Generate Insight Brief'}
          </button>
        </div>

        {brief && (
          <div className="bg-white rounded-xl shadow-sm border p-6 mb-8 animate-fadeIn space-y-6">
            <h2 className="text-xl font-semibold text-gray-900">AI‑Generated Brief</h2>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-1">Signal</h3>
              <p className="text-gray-900 text-lg font-medium">{brief.signal}</p>
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-1">Why it matters now</h3>
              <p className="text-gray-700">{brief.why_it_matters_now}</p>
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-1">Who cares</h3>
              <p className="text-gray-700">{brief.who_cares}</p>
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-2">Campaign ideas</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {brief.campaign_ideas.map((campaign, i) => (
                  <div key={i} className="border border-gray-200 rounded-lg p-4 bg-gray-50">
                    <p className="font-medium text-gray-900 mb-2">{campaign.idea}</p>
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs bg-blue-100 text-blue-800 mb-2">
                      {campaign.channel}
                    </span>
                    <p className="text-sm text-gray-600">{campaign.why_it_works}</p>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-1">Watch out</h3>
              <p className="text-gray-700">{brief.watch_out}</p>
            </div>
          </div>
        )}

        <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
          <div className="px-6 py-4 border-b bg-gray-50">
            <h2 className="font-semibold text-gray-900">Source Items</h2>
          </div>
          <div className="divide-y">
            {cluster.items.map((item) => (
              <div key={item.id} className="p-6 hover:bg-gray-50 transition">
                <div className="flex justify-between items-start gap-4">
                  <div className="flex-1">
                    <a
                      href={item.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-lg font-medium text-blue-600 hover:underline"
                    >
                      {item.title}
                    </a>
                    <div className="flex items-center gap-3 text-sm text-gray-500 mt-1">
                      <span>{item.author || 'Unknown author'}</span>
                      <span>•</span>
                      <span>{new Date(item.published_at).toLocaleDateString()}</span>
                      <span>•</span>
                      <span className="inline-flex items-center gap-1">
                        ⭐ {item.score}
                      </span>
                      <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs bg-gray-100">
                        {item.source?.name || 'RSS'}
                      </span>
                    </div>
                    <p className="mt-2 text-gray-600 line-clamp-3">{item.content}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}