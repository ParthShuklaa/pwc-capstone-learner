import React, { useEffect, useState } from 'react';
import { api, setToken } from './api.js';
import Login from './pages/Login.jsx';
import Ask from './pages/Ask.jsx';
import ManagerQueue from './pages/ManagerQueue.jsx';
import Progress from './pages/Progress.jsx';

export default function App() {
  const [user, setUser] = useState(() => JSON.parse(sessionStorage.getItem('user') || 'null'));
  const [page, setPage] = useState('ask');
  const [project, setProject] = useState(null);

  useEffect(() => {
    if (user) api.project().then(setProject).catch(() => setProject(null));
  }, [user]);

  const onLogin = ({ token, user: u }) => {
    setToken(token);
    sessionStorage.setItem('user', JSON.stringify(u));
    setUser(u);
  };
  const logout = () => { setToken(null); sessionStorage.removeItem('user'); setUser(null); };

  if (!user) return <Login onLogin={onLogin} />;

  return (
    <div className="shell">
      <header>
        <strong>{project ? project.name : 'Capstone Agent Console'}</strong>
        <nav>
          <button className={page === 'ask' ? 'active' : ''} onClick={() => setPage('ask')}>Ask</button>
          {user.role === 'manager' && (
            <button className={page === 'queue' ? 'active' : ''} onClick={() => setPage('queue')}>Approval queue</button>
          )}
          <button className={page === 'progress' ? 'active' : ''} onClick={() => setPage('progress')}>Progress</button>
        </nav>
        <span className="who">{user.name} ({user.role}) <button onClick={logout}>Log out</button></span>
      </header>
      <main>
        {page === 'ask' && <Ask project={project} />}
        {page === 'queue' && <ManagerQueue />}
        {page === 'progress' && <Progress />}
      </main>
    </div>
  );
}
