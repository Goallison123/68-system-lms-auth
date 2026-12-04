import ClassFeed from "../components/Feed";
import { Header } from "../components/Header";
import { Sidebar } from "../components/Sidebar";
import Footer from "../components/Footer";
import { ChevronRight, LayoutDashboard} from "lucide-react";
import { Button } from "../components/Button";

export default function Dashboard({role}: {role: string}) {
    return (
        <>
            <Header />
            <div className="flex min-h-screen">
                <aside className="w-64 shrink-0 border-r bg-white p-4">
                    <Sidebar />
                </aside>
                <main className="min-w-0 flex-1 p-6">
                    <div className="mb-6 flex items-center gap-3 border-b border-gray-200 pb-5">
                        <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-emerald-700">
                            <LayoutDashboard aria-hidden="true" size={21} />
                        </div>
                        <div>
                            <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs font-medium text-gray-500">
                                <span>Workspace</span>
                                <ChevronRight aria-hidden="true" size={14} />
                                <span className="text-emerald-700">Dashboard</span>
                            </nav>

                        </div>
                    </div>
                    <div className="mb-6 flex justify-between">
                        <div className="text-emerald-500 font-sans font-extrabold">
                            <p>All about the day <span className="font-sans font-extrabold text-gray-700">{new Date().getDay().toLocaleString()} / {new Date().getMonth()} / {new Date().getFullYear()}</span></p>
                        </div>
                        <ClassFeed />
                    </div>
                </main>
            </div>
            <Footer />
        </>
    );
}
