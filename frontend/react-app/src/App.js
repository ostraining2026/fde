import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Authenticator, useAuthenticator } from '@aws-amplify/ui-react';
import '@aws-amplify/ui-react/styles.css';
import Navbar from './components/Navbar';
import Products from './components/Products';
import Cart from './components/Cart';
import Orders from './components/Orders';
import { api } from './api';
import { CartProvider } from './CartContext';
import './App.css';

// Set by .env.development for `npm start`. Never set for `npm run build`, so the
// deployed AWS build always uses Cognito.
const LOCAL_MODE = process.env.REACT_APP_LOCAL_MODE === 'true';

// Stand-in for a signed-in user when running locally without Cognito. Kept as a module
// constant so its identity is stable across renders. The backend services fall back to
// the same user id when they receive no token.
const LOCAL_USER = {
  username: 'test-user-123',
  signInDetails: { loginId: 'test-user-123@example.com' },
};
const noopSignOut = () => {};

function AppShell({ user, signOut, showLogin, setShowLogin }) {
  useEffect(() => {
    if (user) {
      setShowLogin(false);
      const email = user.signInDetails?.loginId || user.username;
      const name = user.username;
      api.getProfile().catch(() => {
        api.createProfile(email, name)
          .catch((err) => console.error('Failed to create profile:', err));
      });
    }
  }, [user]);

  return (
    <CartProvider user={user}>
      <Router>
        <div className="App">
          <Navbar signOut={signOut} user={user} onSignInClick={() => setShowLogin(true)} />
          {showLogin && !user && (
            <div className="login-overlay" onClick={(e) => { if (e.target === e.currentTarget) setShowLogin(false); }}>
              <div className="login-modal">
                <Authenticator signUpAttributes={['email', 'name']} />
              </div>
            </div>
          )}
          <Routes>
            <Route path="/" element={<Products user={user} onSignInClick={() => setShowLogin(true)} />} />
            <Route path="/cart" element={<Cart user={user} onSignInClick={() => setShowLogin(true)} />} />
            <Route path="/orders" element={<Orders user={user} onSignInClick={() => setShowLogin(true)} />} />
          </Routes>
        </div>
      </Router>
    </CartProvider>
  );
}

// Cognito-backed app (AWS deployment).
function AuthenticatedShell({ showLogin, setShowLogin }) {
  const { user, signOut } = useAuthenticator((context) => [context.user]);
  return <AppShell user={user} signOut={signOut} showLogin={showLogin} setShowLogin={setShowLogin} />;
}

function App() {
  const [showLogin, setShowLogin] = useState(false);

  if (LOCAL_MODE) {
    return (
      <AppShell user={LOCAL_USER} signOut={noopSignOut} showLogin={false} setShowLogin={setShowLogin} />
    );
  }

  return (
    <Authenticator.Provider>
      <AuthenticatedShell showLogin={showLogin} setShowLogin={setShowLogin} />
    </Authenticator.Provider>
  );
}

export default App;
