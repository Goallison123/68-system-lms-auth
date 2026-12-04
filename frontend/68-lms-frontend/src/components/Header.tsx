import { NAV_CONFIG } from "../helpers/links";
import { Link } from "react-router-dom";

export function Header() {
    const storedUser = typeof window !== "undefined" ? window.localStorage.getItem("user") : null;
    let databaseUser: { role?: string; name?: string };
    try {
        databaseUser = storedUser ? JSON.parse(storedUser) : {};
    } catch {
        databaseUser = {};
    }

    const storedRole = databaseUser.role ?? (typeof window !== "undefined" ? window.localStorage.getItem("role") : null);
    const roleKey = storedRole?.toLowerCase();
    const navRole = roleKey && Object.prototype.hasOwnProperty.call(NAV_CONFIG, roleKey)
        ? (roleKey as keyof typeof NAV_CONFIG)
        : null;
    const role = navRole
        ? navRole.replace(/^\w/, (character) => character.toUpperCase())
        : "Dashboard";
    const activePath = typeof window !== "undefined" ? window.location.pathname : "";

    return (
        <header className="flex h-16 w-full items-center justify-between border-b border-gray-200 bg-white px-6">
            <div className="flex items-center gap-3">
                <div className="flex items-center justify-center text-emerald-700 text-2xl">
                    <p className="font-bold">
                        <span className="">68 SYSTEM LMS </span> - {role} Dashboard</p>
                </div>
            </div>
            <nav className="hidden items-center gap-8 md:flex">
                {navRole && NAV_CONFIG[navRole].map((link) => {
                    const isActive = activePath === link.path;

                    return (
                        <div key={link.path} className="flex items-center gap-3">
                            <Link to={link.path} className={`inline-flex min-h-12 items-center rounded-md px-5 py-3 transition-colors ${isActive ? "bg-emerald-50 text-emerald-600" : "text-gray-600 hover:bg-emerald-500 hover:text-white"}`}>
                                {link.label}
                            </Link>
                        </div>
                    )
                })}
            </nav>

            <div className="flex items-center gap-3">
                <span className="text-sm font-medium text-gray-700">
                {databaseUser.name ?? "Account"}
                </span>
                <img
                src="https://i.pravatar.cc/100?img=12"
                alt="User avatar"
                className="h-9 w-9 rounded-full border border-gray-200 object-cover"
                />
                <button aria-label="Account menu" className="text-gray-500">
                ▾
                </button>
            </div>

        </header>
    )
}