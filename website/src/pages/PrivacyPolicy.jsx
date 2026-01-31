import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import { ArrowLeft, Shield, Lock, Eye, FileText } from 'lucide-react';
import { Link } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';

const PrivacyPolicy = () => {
    useEffect(() => {
        window.scrollTo(0, 0);
    }, []);

    return (
        <div className="min-h-screen bg-[#020617] text-slate-200 selection:bg-sky-500/30">
            <Header />

            <main className="pt-32 pb-20">
                <div className="container mx-auto px-6 max-w-4xl">
                    <Link to="/" className="inline-flex items-center gap-2 text-sky-400 hover:text-sky-300 transition-colors mb-12 group">
                        <ArrowLeft size={20} className="group-hover:-translate-x-1 transition-transform" />
                        Ana Sayfaya Dön
                    </Link>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="glass-morphism rounded-[2.5rem] p-8 md:p-16 border-white/5 relative overflow-hidden"
                    >
                        <div className="absolute top-0 right-0 w-64 h-64 bg-sky-500/5 rounded-full blur-[100px]" />

                        <div className="flex items-center gap-4 mb-8">
                            <div className="w-12 h-12 rounded-xl bg-sky-500/10 flex items-center justify-center border border-sky-500/20 text-sky-400">
                                <Shield size={24} />
                            </div>
                            <h1 className="text-4xl md:text-5xl font-bold tracking-tight">Gizlilik Politikası</h1>
                        </div>

                        <div className="space-y-12 text-slate-400 leading-relaxed text-lg">
                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4">1. Giriş</h2>
                                <p>
                                    BelediyeAsistanı ("biz", "bize" veya "bizim"), verilerinizin gizliliğine ve güvenliğine en üst düzeyde önem verir. Bu Gizlilik Politikası, belediyeler ve vatandaşlar arasındaki iletişim süreçlerinde yapay zeka servislerimizi kullanırken verilerin nasıl işlendiğini açıklar.
                                </p>
                            </section>

                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-3">
                                    <Lock size={24} className="text-sky-400" />
                                    2. KVKK ve Veri Güvenliği
                                </h2>
                                <p>
                                    Sistemimiz, 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) ile tam uyumlu olarak tasarlanmıştır. Veriler Türkiye sınırlarındaki güvenli sunucularda barındırılır ve uçtan uca şifreleme (E2EE) yöntemleri ile korunur.
                                </p>
                            </section>

                            <section className="bg-white/5 rounded-3xl p-8 border border-white/10">
                                <h2 className="text-xl font-bold text-white mb-4 italic">Bizi Neden Tercih Etmelisiniz?</h2>
                                <ul className="space-y-4">
                                    <li className="flex items-start gap-3">
                                        <div className="w-1.5 h-1.5 rounded-full bg-sky-500 mt-2.5 shrink-0" />
                                        <span><strong>Minizmal Veri Tutma:</strong> Sadece talebin çözümü için gerekli olan verileri işliyoruz.</span>
                                    </li>
                                    <li className="flex items-start gap-3">
                                        <div className="w-1.5 h-1.5 rounded-full bg-sky-500 mt-2.5 shrink-0" />
                                        <span><strong>Anonimleştirme:</strong> AI modelleme süreçlerinde kişisel veriler maskelenerek anonim hale getirilir.</span>
                                    </li>
                                </ul>
                            </section>

                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4 flex items-center gap-3">
                                    <Eye size={24} className="text-sky-400" />
                                    3. Verilerin Kullanımı
                                </h2>
                                <p>
                                    Toplanan veriler yalnızca belediye hizmetlerinin iyileştirilmesi, vatandaş taleplerinin hızlıca çözüme kavuşturulması ve sistem performansının optimize edilmesi amacıyla kullanılır. Verileriniz hiçbir koşulda reklam veya pazarlama amaçlı üçüncü şahıslara satılmaz.
                                </p>
                            </section>

                            <section>
                                <h2 className="text-2xl font-bold text-white mb-4">4. Haklarınız</h2>
                                <p>
                                    Vatandaşlar ve kurumlar, sistemimizde kayıtlı verileri hakkında her zaman bilgi alma, düzeltme talep etme veya verilerin silinmesini isteme hakkına sahiptir. Bu taleplerinizi info@belediyeasistani.com adresine iletebilirsiniz.
                                </p>
                            </section>
                        </div>
                    </motion.div>
                </div>
            </main>

            <Footer />
        </div>
    );
};

export default PrivacyPolicy;
