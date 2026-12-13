import ClassFeed from "../components/Feed";
import { Header } from "../components/Header";
import { Sidebar } from "../components/Sidebar";
import Footer from "../components/Footer";
import { ChevronRight, LayoutDashboard } from "lucide-react";
import { useEffect, useState } from "react";

type Question = Record<string, unknown>;

const displayValue = (value: unknown): string =>
    typeof value === "string" || typeof value === "number" ? String(value) : "";

export default function Dashboard({ role }: { role: string }) {
    const [questions, setQuestions] = useState<Question[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [classId, setClassId] = useState("");

    useEffect(() => {
        const controller = new AbortController();

        const fetchQuestions = async (): Promise<void> => {
            const selectedClassId = localStorage.getItem("class_id") ?? "";
            setClassId(selectedClassId);

            if (!selectedClassId) {
                setError("Select a class to see its latest questions.");
                setLoading(false);
                return;
            }

            try {
                setLoading(true);
                setError("");
                const accessToken = localStorage.getItem("access_token");
                const res = await fetch(
                    `http://127.0.0.1:8000/api/v1/questions/${encodeURIComponent(selectedClassId)}/`,
                    {
                        headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : {},
                        signal: controller.signal,
                    },
                );

                if (!res.ok) {
                    throw new Error(`Unable to load questions (${res.status}).`);
                }

                const data: unknown = await res.json();
                if (
                    !Array.isArray(data) ||
                    !data.every(
                        (item): item is Question =>
                            typeof item === "object" && item !== null && !Array.isArray(item),
                    )
                ) {
                    throw new Error("The questions response has an unexpected format.");
                }
                setQuestions(data);
            } catch (caughtError) {
                if (caughtError instanceof Error && caughtError.name === "AbortError") return;
                setError(caughtError instanceof Error ? caughtError.message : "An unexpected error occurred.");
            } finally {
                if (!controller.signal.aborted) setLoading(false);
            }
        };

        void fetchQuestions();
        return () => controller.abort();
    }, []);

    void role;

    return (
        <div className="flex min-h-screen w-full flex-col overflow-x-hidden bg-gray-50">
            <Header />

            <div className="mx-auto flex w-full max-w-[1600px] flex-1">
                <aside className="hidden w-56 shrink-0 border-r border-gray-200 bg-white p-4 lg:block xl:w-64">
                    <Sidebar />
                </aside>

                <main className="min-w-0 flex-1 p-3 sm:p-4 lg:p-6">
                    <div className="mb-4 flex items-center gap-3 border-b border-gray-200 pb-4 lg:mb-6 lg:pb-5">
                        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-emerald-700 lg:h-11 lg:w-11">
                            <LayoutDashboard aria-hidden="true" size={21} />
                        </div>
                        <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs font-medium text-gray-500">
                            <span>Workspace</span>
                            <ChevronRight aria-hidden="true" size={14} />
                            <span className="text-emerald-700">Dashboard</span>
                        </nav>
                    </div>

                    <div className="flex flex-2 flex-col gap-6 lg:flex-row lg:gap-8">
                        <section className="min-w-0 space-y-4" aria-labelledby="questions-heading">
                            <div className="rounded-2xl border border-gray-200 bg-white p-4 shadow-sm sm:p-5">
                                <p className="text-sm font-medium text-emerald-700">Your learning community</p>
                                <h1 id="questions-heading" className="mt-1 text-xl font-bold tracking-tight text-gray-900 sm:text-2xl">
                                    Latest questions
                                </h1>
                                <p className="mt-1 text-sm text-gray-500">Conversations and questions from your class.</p>
                            </div>

                            {loading ? (
                                <div className="rounded-2xl border border-gray-200 bg-white p-8 text-center text-sm text-gray-500" role="status">
                                    Loading questions...
                                </div>
                            ) : error ? (
                                <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-700" role="alert">
                                    {error}
                                </div>
                            ) : questions.length === 0 ? (
                                <div className="rounded-2xl border border-dashed border-gray-300 bg-white p-8 text-center sm:p-10">
                                    <p className="font-semibold text-gray-800">Nothing here yet</p>
                                    <p className="mt-1 text-sm text-gray-500">New class questions will show up here.</p>
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    {questions.map((question, index) => {
                                        const title = displayValue(question.title ?? question.question);
                                        const body = displayValue(question.content ?? question.body ?? question.description);
                                        const author = displayValue(question.author_name ?? question.author ?? question.username);
                                        const createdAt = displayValue(question.created_at ?? question.createdAt);

                                        return (
                                            <article
                                                key={displayValue(question.id) || index}
                                                className="min-w-0 rounded-2xl border border-gray-200 bg-white p-4 shadow-sm sm:p-5"
                                            >
                                                <div className="mb-4 flex items-center gap-3">
                                                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-emerald-100 font-semibold text-emerald-800" aria-hidden="true">
                                                        {(author || "Q").charAt(0).toUpperCase()}
                                                    </div>
                                                    <div className="min-w-0">
                                                        <p className="truncate text-sm font-semibold text-gray-900">{author || "Class member"}</p>
                                                        {createdAt && <p className="text-xs text-gray-500">{createdAt}</p>}
                                                    </div>
                                                </div>
                                                {title && <h2 className="break-words text-base font-semibold text-gray-900">{title}</h2>}
                                                {body && <p className="mt-2 break-words whitespace-pre-wrap text-sm leading-6 text-gray-600">{body}</p>}
                                                {!title && !body && <p className="break-words text-sm text-gray-600">{JSON.stringify(question)}</p>}
                                            </article>
                                        );
                                    })}
                                </div>
                            )}
                        </section>

                        <aside className="min-w-0 space-y-4">
                            <section className="rounded-2xl border border-gray-200 bg-white p-4 shadow-sm sm:p-5" aria-labelledby="classes-heading">
                                <h2 id="classes-heading" className="text-lg font-bold text-gray-900">Your class</h2>
                                <p className="mt-1 text-sm text-gray-500">Currently selected learning space</p>
                                {classId ? (
                                    <div className="mt-4 rounded-xl bg-emerald-50 p-4">
                                        <p className="text-xs font-medium uppercase tracking-wide text-emerald-700">Class ID</p>
                                        <p className="mt-1 break-all font-semibold text-emerald-950">{classId}</p>
                                    </div>
                                ) : (
                                    <p className="mt-4 rounded-xl bg-gray-50 p-4 text-sm text-gray-600">Choose a class to get started.</p>
                                )}
                            </section>
                            <ClassFeed />
                        </aside>
                    </div>
                </main>
            </div>

            <Footer />
        </div>
    );
}
