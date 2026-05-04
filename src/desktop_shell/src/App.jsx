/**
 * VA Admin — Main Application Shell
 */

import { useState, useEffect } from 'react';
import SetupPage from './pages/SetupPage.jsx';
import Sidebar from './components/Sidebar.jsx';
import TopNavBar from './components/TopNavBar.jsx';
import Dashboard from './pages/Dashboard.jsx';
import BriefingView from './pages/BriefingView.jsx';
import MailReview from './pages/MailReview.jsx';
import CalendarView from './pages/CalendarView.jsx';
import TasksView from './pages/TasksView.jsx';
import SettingsView from './pages/SettingsView.jsx';
import LearningDashboard from './pages/LearningDashboard.jsx';

const API = 'http://127.0.0.1:8100';

const PAGES = {
  dashboard:    { title: 'Dashboard', component: Dashboard },
  briefings:    { title: 'Briefing', component: BriefingView },
  mail:         { title: 'Emails', component: MailReview },
  calendar:     { title: 'Calendar', component: CalendarView },
  tasks:        { title: 'Tasks', component: TasksView },
  confidential: { title: 'Confidential', component: LearningDashboard },
  settings:     { title: 'Settings', component: SettingsView },
};

export default function App() {
  const [isSetup, setIsSetup] = useState(null);
  const [activePage, setActivePage] = useState('dashboard');
  const [authInfo, setAuthInfo] = useState({});

  useEffect(() => { checkAuth(); }, []);

  const checkAuth = async () => {
    try {
      const res = await fetch(`${API}/api/auth/status`);
      const data = await res.json();
      setAuthInfo(data);
      setIsSetup(data.is_setup);
    } catch (e) {
      setIsSetup(false);
    }
  };

  const handleSetupComplete = () => {
    setIsSetup(true);
    checkAuth();
  };

  // Loading
  if (isSetup === null) {
    return (
      <div className="h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <div className="text-4xl mb-4 animate-pulse">⬡</div>
          <p className="text-on-surface-variant font-label text-sm">Loading agent...</p>
        </div>
      </div>
    );
  }

  // Onboarding
  if (!isSetup) {
    return <SetupPage onComplete={handleSetupComplete} />;
  }

  // Main App
  const { component: PageComponent } = PAGES[activePage] || PAGES.dashboard;

  return (
    <div className="bg-background text-on-background font-body antialiased min-h-screen flex">
      <Sidebar activePage={activePage} onNavigate={setActivePage} />
      <main className="ml-64 flex-1 flex flex-col min-h-screen">
        <TopNavBar />
        <PageComponent authInfo={authInfo} />
      </main>
    </div>
  );
}
