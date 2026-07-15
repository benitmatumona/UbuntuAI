import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import { Home as HomeIcon, LayoutDashboard, Map, Sparkles, Settings as SettingsIcon } from "lucide-react";
import Home from "./pages/Home";
import HouseholdDashboard from "./pages/HouseholdDashboard";
import MunicipalityDashboard from "./pages/MunicipalityDashboard";
import Recommendations from "./pages/Recommendations";
import Settings from "./pages/Settings";
import Login from "./pages/Login";
import { cn } from "./lib/utils";
import { AuthProvider } from "./lib/auth";

const NAV_ITEMS = [
  { to: "/", label: "Home", icon: HomeIcon },
  { to: "/household", label: "Household", icon: LayoutDashboard },
  { to: "/municipality", label: "Municipality", icon: Map },
  { to: "/recommendations", label: "Recommendations", icon: Sparkles },
  { to: "/settings", label: "Settings", icon: SettingsIcon },
];

function NavBar() {
  return (
    <header className="border-b border-line bg-paper-raised">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 h-14 flex items-center gap-6">
        <span className="font-meter text-sm font-semibold text-ink tracking-tight">UbuntuAI</span>

        {/* Desktop nav — hidden on small screens, replaced by the bottom tab bar */}
        <nav className="hidden sm:flex gap-1">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-card transition-colors",
                  isActive ? "bg-ink text-paper" : "text-ink-soft hover:bg-paper"
                )
              }
            >
              <item.icon size={14} />
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="ml-auto">
          <NavLink
            to="/login"
            className="text-xs text-ink-soft hover:text-ink transition-colors"
          >
            Sign in
          </NavLink>
        </div>
      </div>
    </header>
  );
}

function MobileTabBar() {
  return (
    <nav
      className="sm:hidden fixed bottom-0 left-0 right-0 border-t border-line bg-paper-raised flex"
      style={{ paddingBottom: "env(safe-area-inset-bottom, 0px)" }}
    >
      {NAV_ITEMS.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          end={item.to === "/"}
          className={({ isActive }) =>
            cn(
              "flex-1 flex flex-col items-center gap-0.5 py-2 text-[10px]",
              isActive ? "text-ink" : "text-ink-soft"
            )
          }
        >
          <item.icon size={18} />
          {item.label}
        </NavLink>
      ))}
    </nav>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="min-h-screen bg-paper font-sans">
          <NavBar />
          {/* pb-16 keeps content clear of the fixed mobile tab bar; sm:pb-0 removes it on desktop */}
          <div className="pb-16 sm:pb-0">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/household" element={<HouseholdDashboard />} />
              <Route path="/municipality" element={<MunicipalityDashboard />} />
              <Route path="/recommendations" element={<Recommendations />} />
              <Route path="/settings" element={<Settings />} />
              <Route path="/login" element={<Login />} />
            </Routes>
          </div>
          <MobileTabBar />
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}
