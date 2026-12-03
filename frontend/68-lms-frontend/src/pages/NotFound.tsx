import { Link } from "react-router-dom";

export default function NotFound() {
    return (
        <main className="flex min-h-screen flex-col items-center justify-center gap-4 px-6 text-center">
            <p className="text-sm font-semibold uppercase tracking-wide text-emerald-700">404</p>
            <h1 className="text-3xl font-bold text-gray-900">Page not found</h1>
            <p className="text-gray-600">The page you are looking for does not exist.</p>
            <Link to="/" className="text-emerald-700 underline">
                Return to your dashboard
            </Link>
        </main>
    );
}
