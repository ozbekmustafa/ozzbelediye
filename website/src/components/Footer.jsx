import React from 'react';
import { motion } from 'framer-motion';
import { Mail } from 'lucide-react';
import { Link } from 'react-router-dom';
import logo from '../assets/logo.png';

const Footer = () => {
    const [formData, setFormData] = React.useState({
        name: '',
        organization: '',
        phone: '',
        email: '',
        message: ''
    });
    const [status, setStatus] = React.useState({ type: '', message: '' });
    const [loading, setLoading] = React.useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setStatus({ type: '', message: '' });

        try {
            const response = await fetch('/sendmail.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData),
            });

            const data = await response.json();

            if (response.ok) {
                setStatus({ type: 'success', message: data.message });
                setFormData({ name: '', organization: '', phone: '', email: '', message: '' });
            } else {
                setStatus({ type: 'error', message: data.message || 'Bir hata oluştu.' });
            }
        } catch (error) {
            setStatus({ type: 'error', message: 'Sunucuya bağlanılamadı.' });
        } finally {
            setLoading(false);
        }
    };

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    return (
        <footer className="relative bg-[#020617] border-t border-white/5 pt-24 pb-12 overflow-hidden">
            {/* Background Glow */}
            <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-px bg-gradient-to-r from-transparent via-sky-500/50 to-transparent" />

            <div className="container mx-auto px-6 relative z-10">
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-16 mb-20">
                    {/* Brand Section */}
                    <div className="lg:col-span-4">
                        <div className="flex items-center gap-3 mb-8">
                            <div className="w-14 h-14 rounded-2xl bg-slate-900/50 flex items-center justify-center border border-white/10 group overflow-hidden shadow-2xl backdrop-blur-sm relative">
                                <div className="absolute inset-0 bg-gradient-to-br from-sky-500/10 to-indigo-600/10 opacity-0 group-hover:opacity-100 transition-opacity" />
                                <img src={logo} alt="BelediyeAsistanı Logo" className="w-full h-full object-contain p-0.5 group-hover:scale-110 transition-transform duration-300 relative z-10" />
                            </div>
                            <span className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400">
                                BelediyeAsistanı
                            </span>
                        </div>
                        <p className="text-slate-400 text-lg leading-relaxed max-w-sm mb-10">
                            Türkiye'nin belediyeler için özelleştirilmiş ilk ve en gelişmiş yapay zeka ekosistemi. Vatandaş iletişimini geleceğe taşıyoruz.
                        </p>
                    </div>

                    {/* Quick Links */}
                    <div className="lg:col-span-2">
                        <h4 className="text-white font-bold text-lg mb-8 tracking-tight text-glow">Hızlı Erişim</h4>
                        <ul className="space-y-4">
                            <li><a href="#features" className="text-slate-400 hover:text-sky-400 transition-colors inline-block">Özellikler</a></li>
                            <li><a href="#process" className="text-slate-400 hover:text-sky-400 transition-colors inline-block">Nasıl Çalışır?</a></li>
                            <li><a href="#" className="text-slate-400 hover:text-sky-400 transition-colors inline-block">Güvenlik & KVKK</a></li>
                        </ul>
                    </div>

                    {/* Contact - Contact Form Area */}
                    <div id="contact" className="lg:col-span-6 scroll-mt-32">
                        <div className="glass-morphism rounded-3xl p-8 border-white/5 relative overflow-hidden group">
                            <div className="absolute top-0 right-0 w-32 h-32 bg-sky-500/10 rounded-full blur-3xl group-hover:bg-sky-500/20 transition-colors" />
                            <h4 className="text-2xl font-bold text-white mb-4 relative z-10 text-glow">Bize Ulaşın</h4>

                            <form onSubmit={handleSubmit} className="space-y-4 relative z-10">
                                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                                    <input
                                        type="text"
                                        name="name"
                                        placeholder="Adınız Soyadınız"
                                        value={formData.name}
                                        onChange={handleChange}
                                        required
                                        className="w-full px-5 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder:text-slate-500 focus:outline-none focus:border-sky-500/50 transition-colors"
                                    />
                                    <input
                                        type="text"
                                        name="organization"
                                        placeholder="Kuruluş / Belediye Adı"
                                        value={formData.organization}
                                        onChange={handleChange}
                                        required
                                        className="w-full px-5 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder:text-slate-500 focus:outline-none focus:border-sky-500/50 transition-colors"
                                    />
                                    <input
                                        type="tel"
                                        name="phone"
                                        placeholder="Telefon Numaranız"
                                        value={formData.phone}
                                        onChange={handleChange}
                                        required
                                        className="w-full px-5 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder:text-slate-500 focus:outline-none focus:border-sky-500/50 transition-colors"
                                    />
                                    <input
                                        type="email"
                                        name="email"
                                        placeholder="E-posta Adresiniz"
                                        value={formData.email}
                                        onChange={handleChange}
                                        required
                                        className="w-full px-5 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder:text-slate-500 focus:outline-none focus:border-sky-500/50 transition-colors"
                                    />
                                </div>
                                <textarea
                                    name="message"
                                    placeholder="Mesajınız"
                                    rows="4"
                                    value={formData.message}
                                    onChange={handleChange}
                                    required
                                    className="w-full px-5 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder:text-slate-500 focus:outline-none focus:border-sky-500/50 transition-colors resize-none"
                                ></textarea>

                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="w-full py-4 rounded-xl bg-white text-slate-950 font-bold flex items-center justify-center gap-2 hover:bg-sky-50 transition-all shadow-lg active:scale-[0.98] disabled:opacity-50"
                                >
                                    {loading ? (
                                        <div className="w-6 h-6 border-2 border-slate-950/20 border-t-slate-950 rounded-full animate-spin" />
                                    ) : (
                                        <><Mail size={20} /> Gönder</>
                                    )}
                                </button>

                                {status.message && (
                                    <motion.div
                                        initial={{ opacity: 0, y: 10 }}
                                        animate={{ opacity: 1, y: 0 }}
                                        className={`p-4 rounded-xl text-sm font-medium ${status.type === 'success' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-red-500/10 text-red-400 border border-red-500/20'
                                            }`}
                                    >
                                        {status.message}
                                    </motion.div>
                                )}
                            </form>
                        </div>
                    </div>
                </div>

                <div className="border-t border-white/5 pt-12 flex flex-col md:flex-row justify-between items-center gap-6">
                    <p className="text-slate-500 text-sm font-medium">
                        © 2026 BelediyeAsistanı. Tüm hakları saklıdır.
                    </p>
                    <div className="flex gap-8 text-sm">
                        <Link to="/gizlilik" className="text-slate-500 hover:text-slate-300 transition-colors">Gizlilik Politikası</Link>
                        <Link to="/sartlar" className="text-slate-500 hover:text-slate-300 transition-colors">Kullanım Şartları</Link>
                    </div>
                </div>
            </div>
        </footer>
    );
};

export default Footer;
