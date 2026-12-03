import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Login from "../pages/Login";
import ProtectedRoute from "./ProtectedRoutes";
import { Unauthorized } from "../pages/Unauthorized";
import Dashboard from "../pages/Dashboard";
import NotFound from "../pages/NotFound";

const roleDashboard: Record<string, string> = {
    admin: "/admin/dashboard",
    teacher: "/teacher/dashboard",
    student: "/student/dashboard",
};

function SessionEntry() {
    const token = localStorage.getItem("access_token");
    const role = localStorage.getItem("role")?.toLowerCase();
    const destination = token && role ? roleDashboard[role] : undefined;

    if (token && !destination) {
        return <Navigate to="/unauthorized" replace />;
    }

    return destination ? <Navigate to={destination} replace /> : <Login />;
}

export function AppRoutes() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/login" element={<SessionEntry />} />
                <Route path="/unauthorized" element={<Unauthorized />} />
                <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
                    <Route
                        path="/admin"
                        element={<Navigate to="/admin/dashboard" replace />}
                    />
                    <Route
                        path="/admin/dashboard"
                        element={<Dashboard role="Admin" />}
                    />
                </Route>
                <Route element={<ProtectedRoute allowedRoles={["teacher"]} />}>
                    <Route
                        path="/teacher"
                        element={<Navigate to="/teacher/dashboard" replace />}
                    />
                    <Route
                        path="/teacher/dashboard"
                        element={<Dashboard role="Teacher" />}
                    />
                </Route>
                <Route element={<ProtectedRoute allowedRoles={["student"]} />}>
                    <Route
                        path="/student"
                        element={<Navigate to="/student/dashboard" replace />}
                    />
                    <Route
                        path="/student/dashboard"
                        element={<Dashboard role="Student" />}
                    />
                </Route>
                <Route path="/" element={<SessionEntry />} />
                <Route path="*" element={<NotFound />} />
            </Routes>
        </BrowserRouter>
    );
}
