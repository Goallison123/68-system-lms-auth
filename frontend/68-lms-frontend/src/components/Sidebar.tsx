import {
    School,
    PieChart,
    Settings,
    Radio,
    Video,
    SquareKanbanPlus,
    type LucideIcon,
} from "lucide-react";
import { Link } from "react-router-dom";

type Role = "admin" | "teacher" | "student";

type NavItem = {
    label: string;
    href?: string;
    icon?: LucideIcon;
    badge?: string;
    roles?: Role[];
    items?: { label: string; href: string; badge?: string; roles?: Role[] }[];
};

type NavItemDivider = { divider: true };
type SidebarProps = { role?: Role | null };

const routes: (NavItem | NavItemDivider)[] = [
    {
        label: "Dashboard",
        href: "/dashboard",
        icon: SquareKanbanPlus,
    },
    {
        label: "My live streams",
        href: "/streams",
        icon: Radio,
        roles: ["admin"],
    },
    {
        label: "Past recordings",
        href: "/records",
        icon: Video,
    },
    { divider: true },
    {
        label: "Classes",
        icon: School,
        href: "/classes",
        items: [
            { label: "Calendar", badge: new Date().getDate().toString(), href: "/classes/calendar" },
            { label: "Students", badge: new Date().getDate().toString(), href: "/classes/students", roles: ["admin"] },
        ],
    },
    { divider: true },
    {
        label: "Reporting",
        href: "/reporting",
        icon: PieChart,
        roles: ["admin"],
    },
    {
        label: "Settings",
        href: "/settings",
        icon: Settings,
    },
];

const isAllowed = (role: Role | null | undefined, allowedRoles?: Role[]) =>
    !allowedRoles || (role != null && allowedRoles.includes(role));

export function Sidebar({ role: roleProp }: SidebarProps = {}) {
    const activePath = typeof window !== "undefined" ? window.location.pathname : "";
    const storedRole = typeof window !== "undefined" ? window.localStorage.getItem("role") : null;
    const role = roleProp ?? (storedRole && ["admin", "teacher", "student"].includes(storedRole.toLowerCase())
        ? storedRole.toLowerCase() as Role
        : null);
    const rolePrefix = role ? `/${role}` : "";
    const getPath = (href: string) => `${rolePrefix}${href}`;

    return (
        <nav aria-label="Main navigation" className="space-y-2">
            {routes.map((item, index) => {
                if ("divider" in item) {
                    return <hr key={`divider-${index}`} className="my-3 border-gray-200" />;
                }

                if (!isAllowed(role, item.roles)) return null;

                const Icon = item.icon;
                const path = item.href ? getPath(item.href) : "#";
                const isActive = path === activePath;

                return (
                    <div
                        key={item.label}
                        className={isActive
                            ? "text-emerald-600"
                            : "text-gray-600 hover:text-white hover:bg-emerald-500 rounded-md"}
                    >
                        <Link to={path} className="flex items-center gap-3 rounded-md px-3 py-2">
                            {Icon && <Icon aria-hidden="true" size={18} />}
                            <span>{item.label}</span>
                            {item.badge !== undefined && <span className="ml-auto">{item.badge}</span>}
                        </Link>
                        {item.items && (
                            <ul className="ml-9 space-y-1">
                                {item.items
                                    .filter((subitem) => isAllowed(role, subitem.roles))
                                        .map((subitem) => {
                                            const subitemPath = getPath(subitem.href);
                                            return (
                                        <li key={subitem.href}>
                                            <Link
                                                    to={subitemPath}
                                                    className={`flex justify-between rounded-md px-3 py-2 ${activePath === subitemPath
                                                    ? "bg-emerald-50 text-emerald-600"
                                                    : ""}`}
                                            >   
                                                <span>{subitem.label}</span>
                                                {subitem.badge !== undefined && <span>{subitem.badge}</span>}
                                            </Link>
                                        </li>
                                            );
                                        })}
                            </ul>
                        )}
                    </div>
                );
            })}
        </nav>
    );
}