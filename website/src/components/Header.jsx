import React, { useState, useEffect } from 'react';
import { Menu, X } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';
import logo from '../assets/logo.png';

const Header = () => {
    const location = useLocation();
    const isHome = location.pathname === '/';
    const [isScrolled, setIsScrolled] = useState(false);
    const [isMenuOpen, setIsMenuOpen] = useState(false);

    useEffect(() => {
        const handleScroll = () => {
            setIsScrolled(window.scrollY > 50);
        };
        window.addEventListener('scroll', handleScroll);
        return () => window.removeEventListener('scroll', handleScroll);
    }, []);

    return (
        <header className={`fixed w-full z-50 transition-all duration-300 ${isScrolled ? 'bg-dark-950/80 backdrop-blur-md border-b border-white/10' : 'bg-transparent'}`}>
            <div className="container mx-auto px-6 py-4">
                <div className="flex items-center justify-between">
                    <Link to="/" className="flex items-center gap-3 group">
                        <div className="w-12 h-12 rounded-2xl bg-slate-900/50 flex items-center justify-center border border-white/10 overflow-hidden shadow-2xl backdrop-blur-sm relative">
                            <div className="absolute inset-0 bg-gradient-to-br from-sky-500/10 to-indigo-600/10 opacity-0 group-hover:opacity-100 transition-opacity" />
                            <img src={logo} alt="BelediyeAsistanı Logo" className="w-full h-full object-contain p-0.5 group-hover:scale-110 transition-transform duration-300 relative z-10" />
                        </div>
                        <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400">
                            BelediyeAsistanı
                        </span>
                    </Link>

                    {/* Desktop Menu */}
                    <nav className="hidden md:flex items-center gap-10">
                        <a href={isHome ? "#features" : "/#features"} className="text-gray-300 hover:text-white transition-colors font-medium">Özellikler</a>
                        <a href={isHome ? "#process" : "/#process"} className="text-gray-300 hover:text-white transition-colors font-medium">Süreç</a>
                        <a href={isHome ? "#contact" : "/#contact"} className="px-6 py-2.5 rounded-full bg-white text-dark-950 font-bold hover:bg-sky-50 transition-all shadow-[0_0_20px_rgba(255,255,255,0.1)]">
                            Demo Talep Et
                        </a>
                    </nav>

                    {/* Mobile Toggle */}
                    <button className="md:hidden text-white" onClick={() => setIsMenuOpen(!isMenuOpen)}>
                        {isMenuOpen ? <X /> : <Menu />}
                    </button>
                </div>
            </div>

            {/* Mobile Menu */}
            {isMenuOpen && (
                <div className="md:hidden absolute top-full left-0 w-full bg-dark-950/95 backdrop-blur-xl border-b border-white/10 p-8 flex flex-col gap-6">
                    <a href={isHome ? "#features" : "/#features"} className="text-gray-300 text-lg" onClick={() => setIsMenuOpen(false)}>Özellikler</a>
                    <a href={isHome ? "#process" : "/#process"} className="text-gray-300 text-lg" onClick={() => setIsMenuOpen(false)}>Süreç</a>
                    <a href={isHome ? "#contact" : "/#contact"} className="w-full py-4 bg-white text-dark-950 font-bold rounded-xl mt-4 text-center" onClick={() => setIsMenuOpen(false)}>Demo Talep Et</a>
                </div>
            )}
        </header>
    );
};

export default Header;
