import { useState, useEffect } from 'react';
import FormPopup from './PopForm';

export interface ClassItem {
  id: number | string;
  title: string;
  meta?: string;
  status?: 'LIVE' | 'Upcoming' | 'Ended';
}

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null;

const isClassItem = (value: unknown): value is ClassItem =>
  isRecord(value) &&
  (typeof value.id === 'number' || typeof value.id === 'string') &&
  typeof value.title === 'string' &&
  (value.meta === undefined || typeof value.meta === 'string') &&
  (value.status === undefined ||
    value.status === 'LIVE' ||
    value.status === 'Upcoming' ||
    value.status === 'Ended');

export default function ClassFeed() {
  const [classes, setClasses] = useState<ClassItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState('');
  const [showPopup, setShowPopup] = useState(false);
  const isTeacher = localStorage.getItem('role')?.toLowerCase() === 'teacher';

  useEffect(() => {
    const fetchClasses = async (): Promise<void> => {
      try {
        setLoading(true);
        setError('');

        const userId = localStorage.getItem('user_id');
        const accessToken = localStorage.getItem('access_token');
        if (!userId || !accessToken) {
          setError('Your account ID or session token is missing. Please sign in again.');
          return;
        }

        const res = await fetch(`http://127.0.0.1:8000/api/v1/user/${encodeURIComponent(userId)}/classes/`,
          {
            headers: {
              Authorization: `Bearer ${accessToken}`,
            },
          },
        );
        if (!res.ok) {
          throw new Error(`The classes request failed (${res.status}).`);
        }

        const data: unknown = await res.json();
        if (
          !isRecord(data) ||
          !Array.isArray(data.classes) ||
          !data.classes.every(isClassItem)
        ) {
          throw new Error('The server returned classes in an unexpected format.');
        }

        setClasses(data.classes);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch classes.');
      } finally {
        setLoading(false);
      }
    };

    fetchClasses();
  }, []);

  const handleOpenClass = (id: ClassItem['id']): void => {
    console.log('Open class:', id);
  };

  return (
    <div className="min-h-screen bg-[#f3f6f4] p-6 font-sans text-[#1b3626]">
      <div className="mx-auto max-w-2xl">
        
        {/* Top Bar */}
        <div className="mb-6 flex items-center justify-between">
          <h1 className="text-xl font-bold tracking-tight">Classes</h1>
          {isTeacher && (
            <button
              type="button"
              className="rounded-lg bg-[#16874b] px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-[#126e3d]"
              onClick={() => setShowPopup(true)}
            >
              + New Class
            </button>
          )}
          {showPopup && (
            <FormPopup
              onClose={() => setShowPopup(false)}
              onCreated={(createdClass) => setClasses((current) => [createdClass, ...current])}
            />
          )}
        </div>

        {/* Feed Container */}
        <div className="rounded-2xl border border-[#e2e8e4] bg-white p-5 shadow-sm">
          {loading ? (
            <div className="space-y-3">
              {[1, 2, 3].map((n) => (
                <div key={n} className="h-16 animate-pulse rounded-xl bg-[#f3f6f4]" />
              ))}
            </div>
          ) : classes.length === 0 ? (
            <p role={error ? 'alert' : undefined} className="py-8 text-center text-sm text-gray-500">
              {error || 'No classes found.'}
            </p>
          ) : (
            <div className="divide-y divide-gray-100">
              {classes.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between py-4 first:pt-0 last:pb-0"
                >
                  {/* Left: Thumbnail + Minimal Info */}
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-16 shrink-0 items-center justify-center rounded-lg bg-[#e8efeb] font-bold text-[#16874b]">
                      {item.title.slice(0, 2).toUpperCase()}
                    </div>

                    <div>
                      <div className="flex items-center gap-2">
                        <h2 className="font-semibold text-gray-900">{item.title}</h2>
                        {item.status === 'LIVE' && (
                          <span className="rounded bg-[#16874b] px-1.5 py-0.5 text-[10px] font-bold tracking-wider text-white">
                            LIVE
                          </span>
                        )}
                      </div>
                      <p className="mt-0.5 text-xs text-gray-500">{item.meta}</p>
                    </div>
                  </div>

                  {/* Right: Action Button */}
                  <button
                    type="button"
                    onClick={() => handleOpenClass(item.id)}
                    className="rounded-lg border border-gray-200 px-3.5 py-1.5 text-xs font-medium text-gray-700 transition hover:border-[#16874b] hover:text-[#16874b]"
                  >
                    Open
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
