import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import LoginHeader from "../components/Login/LoginHeader";
import Footer from "../components/Footer";
import { User, Eye, EyeClosed, Verified } from "lucide-react";

type LoginResponse = {
    access: string;
    refresh: string;
    role: string;
    full_name: string;
    user_id?: number | string;
    detail?: string;
};

const isRecord = (value: unknown): value is Record<string, unknown> =>
    typeof value === "object" && value !== null;

export default function Login() {
    const [step, setStep] = useState<"id" | "password">("id");
    const [uniqueID, setUniqueID] = useState("");
    const [password, setPassword] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();

    const getDetectedRoleLabel = (id: string) => {
        const upper = id.trim().toUpperCase();
        if (upper.startsWith("TCH-")) return "Teacher";
        if (upper.startsWith("STD-")) return "Student";
        if (upper.startsWith("ADM-")) return "Admin";
        return "But who are you?";
    };

    const handleNextStep = (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        setError("");

    const formattedID = uniqueID.trim().toUpperCase();
        if (!formattedID) {
            setError("A school-issued unique ID is required.");
            return;
        }

        setUniqueID(formattedID);
        setStep("password");
    };

    const handleChangeId = () => {
        setPassword("");
        setShowPassword(false);
        setError("");
        setStep("id");
    };

    const handleLogin = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        setError("");

        if (!password) {
            setError("Password is required.");
            return;
        }

        setLoading(true);
        try {
            const response = await fetch("http://127.0.0.1:8000/api/v1/auth/login/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    unique_id: uniqueID,
                    password,
                }),
            });

            let payload: unknown;
            try {
                payload = await response.json();
            } catch {
                setError("The server returned an invalid response.");
                return;
            }

            if (!response.ok) {
                const detail =
                    isRecord(payload) && typeof payload.detail === "string"
                        ? payload.detail
                        : "Invalid credentials.";
                setError(detail);
                return;
            }

            if (
                !isRecord(payload) ||
                typeof payload.access !== "string" ||
                typeof payload.refresh !== "string" ||
                typeof payload.role !== "string" ||
                typeof payload.full_name !== "string"
            ) {
                setError("The login response is missing required account information.");
                return;
            }

            const role = payload.role.toLowerCase();
            const roleRoutes: Record<string, string> = {
                admin: "/admin/dashboard",
                teacher: "/teacher/dashboard",
                student: "/student/dashboard",
            };
            const destination = roleRoutes[role];

            if (!destination) {
                setError("Your account has an unsupported role. Please contact your school administrator.");
                return;
            }

            const loginData: LoginResponse = {
                access: payload.access,
                refresh: payload.refresh,
                role,
                full_name: payload.full_name,
            };
            const userId = payload.user_id ?? payload.id;
            if (typeof userId === "number" || typeof userId === "string") {
                loginData.user_id = userId;
            }
            localStorage.setItem("access_token", loginData.access);
            localStorage.setItem("refresh_token", loginData.refresh);
            localStorage.setItem("role", loginData.role);
            localStorage.setItem(
                "user",
                JSON.stringify({
                    id: loginData.user_id,
                    role: loginData.role,
                    name: loginData.full_name,
                }),
            );
            localStorage.removeItem("user_id");
            if (loginData.user_id !== undefined) {
                localStorage.setItem("user_id", String(loginData.user_id));
            }

            navigate(destination, { replace: true });
        } catch {
            setError("Unable to log you in. Check your connection and try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-[#f9fafb] flex flex-col justify-between items-center py-60 font-sans text-[#1f2937]">
            {step === "id" && (
                <div className="w-full max-w-md flex flex-col items-center text-center">
                    <div className="mb-8 flex flex-col items-center">
                        <LoginHeader />
                    </div>
                    <h1 className="text-2xl font-medium text-[#1f2937]">Welcome back</h1>
                    <p className="mt-2 text-sm text-[#6b7280]">Enter your school-issued unique user ID to continue</p>
                    <form onSubmit={handleNextStep} className="mt-7 w-full space-y-5">
                        <div className="relative">
                            <User className="pointer-events-none absolute inset-y-3 left-3.5 flex items-center text-[#239b56]"></User>
                            <input
                                type="text"
                                value={uniqueID}
                                onChange={(event) => setUniqueID(event.target.value)}
                                placeholder="Unique user ID issued by school"
                                autoComplete="username"
                                autoFocus
                                required
                                className="w-full
                                rounded-lg
                                border
                                border-[#d1d5db]
                                bg-white
                                py-3.5
                                pl-11
                                pr-11
                                text-sm
                                text-[#1f2937]
                                placeholder-[#6b7280]
                                shadow-xs
                                transition
                                focus:border-[#239b56]
                                focus: outline-none
                                "
                            />
                        </div>
                        {error && <p role="alert" className="text-left text-xs text-red-600">{error}</p>}
                        <button type="submit" className="w-full rounded-lg bg-[#289e5a] py-3.5 text-sm font-medium text-white shadow-xs tranisition hover:bg-[#218840] active:scale-[0.99] cursor-pointer" >Next</button>
                    </form>
                </div>
            )}

            {step === "password" && (
                <div className="w-full max-w-md flex flex-col items-center text-center">
                    <div className="mb-8 flex flex-col items-center">
                        <LoginHeader />
                    </div>
                    <div className="w-full rounded-2xl bg-white p-8 shadow-20px-10px-30px-rgba(0,0,0,0.06)">
                        <p className="text-center text-xs font-medium text-[#6b7280]">Unique ID</p>
                        <div className="mt-2 flex items-ceter justify-between rounded-lg bg-[#f3f4f6] px-3.5 py-2.5">
                            <Verified className="text-[#239b56]"></Verified>
                            <span className="text-sm font-medium text-[#1f2937] tracking-wide ">{uniqueID}</span>
                            <button type="button" onClick={handleChangeId} 
                            className="
                            text-sm font-medium text-[#198f4b]
                            hover:underline
                            cursor-pointer
                            ">
                                Change
                            </button>
                        </div>
                    
                        <div className="mt-6 text-center">
                            <h2 className="text-2xl font-bold text-[#1f2937]">Welcome back, {getDetectedRoleLabel(uniqueID)}</h2>
                            <p className="mt-1 text-base text-[#374151]">Enter password</p>

                            <form onSubmit={handleLogin} className="mt-6 space-y-4">
                                <div className="relative">
                                    <input
                                        type={showPassword ? "text" : "password"}
                                        value={password}
                                        onChange={(event) => setPassword(event.target.value)}
                                        placeholder="*******"
                                        autoComplete="current-password"
                                        autoFocus
                                        required
                                        className="w-full
                                        rounded-lg
                                        border
                                        border-[#d1d5db]
                                        bg-white
                                        py-3.5
                                        pl-11
                                        pr-11
                                        text-sm
                                        text-[#1f2937]
                                        placeholder-[#6b7280]
                                        shadow-xs
                                        transition
                                        focus:border-[#239b56]
                                        focus: outline-none"
                                    />
                                    <button
                                        type="button"
                                        onClick={() => setShowPassword((visible) => !visible)}
                                        aria-label={showPassword ? "Hide password" : "Show password"}

                                        className="absolute
                                        inset-y-0
                                        right-3.5
                                        flex
                                        items-center
                                        text-[#6b7280]
                                        hover:text-[#1f2937]
                                        cursor-pointer"
                                    >
                                        {showPassword ? <EyeClosed className="text-[#239b56]"></EyeClosed> : <Eye className="text-[#239b56]"></Eye>}
                                    </button>
                                </div>
                                {error && <p role="alert" className="text-left text-xs text-red-600">{error}</p>}
                                <button type="submit" disabled={loading} className="w-full rounded-lg bg-[#289e5a] py-3.5 text-sm font-medium text-white shadow-xs tranisition hover:bg-[#218840] active:scale-[0.99] cursor-pointer">
                                    {loading ? "Signing in..." : "Enter classroom"}
                                </button>
                            </form>
                        </div>
                    </div>
                    
                </div>
            )}
            <Footer />
        </div>
    );
}
