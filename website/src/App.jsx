import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import Header from './components/Header';
import Hero from './components/Hero';
import Stats from './components/Stats';
import Benefits from './components/Benefits';
import FeatureShowcase from './components/FeatureShowcase';
import Workflow from './components/Workflow';
import Footer from './components/Footer';
import PrivacyPolicy from './pages/PrivacyPolicy';
import TermsOfUse from './pages/TermsOfUse';

const Home = () => {
  return (
    <main>
      <Hero />
      <Stats />
      <FeatureShowcase />
      <Benefits />
      <Workflow />

      {/* Enhanced CTA Section */}
      <section className="py-40 relative overflow-hidden bg-grid">
        <div className="absolute inset-0 bg-gradient-to-t from-sky-500/10 via-transparent to-transparent"></div>
        <div className="container mx-auto px-6 relative z-10 text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2 className="text-5xl md:text-7xl font-bold mb-8 tracking-tighter">Belediyenizi <br /> <span className="premium-gradient">Geleceğe Taşıyın</span></h2>
            <p className="text-xl text-slate-400 mb-12 max-w-2xl mx-auto leading-relaxed">
              Şeffaf, hızlı ve yapay zeka destekli yeni nesil vatandaş iletişimi ile fark yaratın.
            </p>
            <div className="flex justify-center">
              <a href="#contact" className="btn-wow text-xl px-12 py-5">
                Hemen Başlayın
              </a>
            </div>
          </motion.div>
        </div>
      </section>
    </main>
  );
};

function App() {
  useEffect(() => {
    document.documentElement.classList.add('dark');
  }, []);

  return (
    <Router>
      <div className="min-h-screen bg-[#020617] text-slate-200 selection:bg-sky-500/30 overflow-x-hidden">
        <div className="noise-bg fixed inset-0 opacity-[0.03] z-[100] pointer-events-none" />

        <div className="relative z-10">
          <Routes>
            <Route path="/" element={
              <>
                <Header />
                <Home />
                <Footer />
              </>
            } />
            <Route path="/gizlilik" element={<PrivacyPolicy />} />
            <Route path="/sartlar" element={<TermsOfUse />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
}

export default App;
