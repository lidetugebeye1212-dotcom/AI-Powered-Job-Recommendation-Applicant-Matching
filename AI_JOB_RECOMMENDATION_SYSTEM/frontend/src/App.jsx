import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import ProtectedRoute, { getDefaultRouteForRole } from "./routes/ProtectedRoute";

import LoginPage from "./pages/auth/LoginPage";
import RegisterPage from "./pages/auth/RegisterPage";

import ApplicantDashboard from "./pages/applicant/ApplicantDashboard";
import JobsBrowsePage from "./pages/applicant/JobsBrowsePage";
import ApplicantProfilePage from "./pages/applicant/ApplicantProfilePage";
import MyApplicationsPage from "./pages/applicant/MyApplicationsPage";

import EmployerDashboard from "./pages/employer/EmployerDashboard";
import PostJobPage from "./pages/employer/PostJobPage";
import JobCandidatesPage from "./pages/employer/JobCandidatesPage";

import AdminDashboard from "./pages/admin/AdminDashboard";

function HomeRedirect() {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={getDefaultRouteForRole(user.role)} replace />;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomeRedirect />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route
            path="/applicant"
            element={
              <ProtectedRoute allowedRoles={["applicant"]}>
                <ApplicantDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/applicant/jobs"
            element={
              <ProtectedRoute allowedRoles={["applicant"]}>
                <JobsBrowsePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/applicant/profile"
            element={
              <ProtectedRoute allowedRoles={["applicant"]}>
                <ApplicantProfilePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/applicant/applications"
            element={
              <ProtectedRoute allowedRoles={["applicant"]}>
                <MyApplicationsPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/employer"
            element={
              <ProtectedRoute allowedRoles={["employer"]}>
                <EmployerDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/employer/post-job"
            element={
              <ProtectedRoute allowedRoles={["employer"]}>
                <PostJobPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/employer/jobs/:jobId/candidates"
            element={
              <ProtectedRoute allowedRoles={["employer"]}>
                <JobCandidatesPage />
              </ProtectedRoute>
            }
          />

          <Route
            path="/admin"
            element={
              <ProtectedRoute allowedRoles={["admin"]}>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
