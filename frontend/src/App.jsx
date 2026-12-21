import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import Navbar from "./components/Navbar";
import Dashboard from "./pages/Dashboard";
import Recommendations from "./pages/Recommendations";
import Companies from "./pages/Companies";
import CompanyDetails from "./pages/CompanyDetails";
import ResumeAnalysis from "./pages/ResumeAnalysis";

export default function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <Sidebar />
        <main className="main-content">
          <Navbar />
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/companies" element={<Companies />} />
            <Route path="/recommendations" element={<Recommendations />} />
            <Route path="/company-details" element={<CompanyDetails />} />
            <Route path="/resume-analysis" element={<ResumeAnalysis />} />
            <Route path="/skill-gap" element={<ResumeAnalysis mode="skill-gap" />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
