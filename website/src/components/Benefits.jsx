import React from 'react';
import { motion } from 'framer-motion';
import { Lock, Settings, Layers, Shield, Users, MessageSquare, Zap, Fingerprint } from 'lucide-react';

const Benefits = () => {
    return (
        <section id="features" className="py-32 relative overflow-hidden bg-grid">
            <div className="container mx-auto px-6">

                <div className="text-center mb-20">
                    <motion.h2
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                        className="text-4xl md:text-6xl font-bold mb-6 tracking-tight"
                    >
                        Talebe Göre Şekillenebilen <br />
                        <span className="premium-gradient uppercase tracking-widest text-3xl md:text-4xl">Butik Ekosistem</span>
                    </motion.h2>
                    <p className="text-slate-400 max-w-2xl mx-auto text-lg">
                        Mevcut süreçlerinize adapte olan, esnek ve yüksek güvenlikli yapay zeka altyapısı.
                    </p>
                </div>

                {/* Bento Grid layout */}
                <div className="grid grid-cols-1 md:grid-cols-12 gap-6 auto-rows-[300px]">

                    {/* Security - Large Card */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        whileInView={{ opacity: 1, scale: 1 }}
                        viewport={{ once: true }}
                        className="md:col-span-8 md:row-span-2 glass-morphism rounded-[2.5rem] p-10 flex flex-col justify-between group overflow-hidden"
                    >
                        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/10 rounded-full blur-[80px] group-hover:bg-emerald-500/20 transition-colors" />
                        <div>
                            <div className="w-16 h-16 rounded-2xl bg-emerald-500/10 flex items-center justify-center mb-8 border border-emerald-500/20">
                                <Shield className="text-emerald-400 w-8 h-8" />
                            </div>
                            <h3 className="text-4xl font-bold mb-6">KVKK Uyumlu</h3>
                            <p className="text-slate-400 text-lg max-w-md leading-relaxed">
                                Türkiye Kişisel Verilerin Korunması Kanunu (KVKK) gerekliliklerine %100 uyum.
                                Tüm veriler uçtan uca şifrelenir ve şeffaf veri işleme politikalarıyla korunur.
                            </p>
                        </div>
                        <div className="flex gap-4 flex-wrap mt-8">
                            {["Şifreli Depolama", "Veri Gizliliği", "Şeffaf Politika", "Düzenli Denetim"].map(tag => (
                                <span key={tag} className="px-4 py-2 rounded-full bg-white/5 border border-white/10 text-xs font-semibold uppercase tracking-widest text-emerald-400/80">
                                    {tag}
                                </span>
                            ))}
                        </div>
                    </motion.div>

                    {/* Scale - Medium Card */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        whileInView={{ opacity: 1, scale: 1 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.1 }}
                        className="md:col-span-4 md:row-span-1 glass-morphism rounded-[2.5rem] p-10 flex flex-col justify-center gap-4 group"
                    >
                        <div className="w-12 h-12 rounded-xl bg-sky-500/10 flex items-center justify-center border border-sky-500/20">
                            <Layers className="text-sky-400 w-6 h-6" />
                        </div>
                        <h3 className="text-2xl font-bold">Esnek Departman</h3>
                        <p className="text-slate-400 text-sm">Belediyenizin organizasyon yapısına uygun dinamik tanımlama.</p>
                    </motion.div>

                    {/* Real-time - Medium Card */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        whileInView={{ opacity: 1, scale: 1 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.2 }}
                        className="md:col-span-4 md:row-span-1 glass-morphism rounded-[2.5rem] p-10 flex flex-col justify-center gap-4 group"
                    >
                        <div className="w-12 h-12 rounded-xl bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20">
                            <Zap className="text-indigo-400 w-6 h-6" />
                        </div>
                        <h3 className="text-2xl font-bold">Anlık Çözüm</h3>
                        <p className="text-slate-400 text-sm">Rutin talepler milisaniyeler içinde yapay zeka tarafından çözülür.</p>
                    </motion.div>

                    {/* Personal - Small Card */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        whileInView={{ opacity: 1, scale: 1 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.3 }}
                        className="md:col-span-4 md:row-span-1 glass-morphism rounded-[2.5rem] p-10 flex flex-col justify-center gap-4 group"
                    >
                        <div className="w-12 h-12 rounded-xl bg-purple-500/10 flex items-center justify-center border border-purple-500/20">
                            <Users className="text-purple-400 w-6 h-6" />
                        </div>
                        <h3 className="text-2xl font-bold">Uzman Atama</h3>
                        <p className="text-slate-400 text-sm">Karmaşık talepler otomatik olarak doğru personele yönlendirilir.</p>
                    </motion.div>

                    {/* Integration - Large Wide Card */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        whileInView={{ opacity: 1, scale: 1 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.4 }}
                        className="md:col-span-8 md:row-span-1 glass-morphism rounded-[2.5rem] p-10 flex items-center justify-between group overflow-hidden"
                    >
                        <div className="relative z-10">
                            <div className="w-12 h-12 rounded-xl bg-pink-500/10 flex items-center justify-center mb-6 border border-pink-500/20">
                                <Settings className="text-pink-400 w-6 h-6" />
                            </div>
                            <h3 className="text-3xl font-bold mb-2">Sorunsuz Entegrasyon</h3>
                            <p className="text-slate-400">Tüm belediye yazılımlarınızla anında uyum.</p>
                        </div>
                        <div className="hidden lg:flex gap-4 opacity-30 grayscale group-hover:grayscale-0 group-hover:opacity-100 transition-all duration-700">
                            <Fingerprint size={80} className="text-white" />
                            <MessageSquare size={80} className="text-white" />
                        </div>
                    </motion.div>
                </div>

            </div>
        </section>
    );
};

export default Benefits;
