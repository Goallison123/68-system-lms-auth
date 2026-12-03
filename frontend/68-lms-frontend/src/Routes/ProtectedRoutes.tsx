import { Navigate, Outlet } from "react-router-dom";

interface ProtectedRouteProps {
    allowedRoles: string[];
}

export default function ProtectedRoute({ allowedRoles }: ProtectedRouteProps) {
    const token = localStorage.getItem("access_token");
    const userRole = localStorage.getItem("role")?.toLowerCase();

    if (!token || !userRole) {
        return <Navigate to="/login" replace />;
    }
        

    if (!allowedRoles.includes(userRole)) {
        return <Navigate to="/unauthorized" replace />;
    }

    return <Outlet />;
}