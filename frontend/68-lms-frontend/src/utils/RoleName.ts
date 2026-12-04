
import { NAV_CONFIG } from "../helpers/links";

export default function RoleName(){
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

}