import { useEffect, useState } from 'react'
import { ArrowUpRight, Mail, MapPin, Phone } from 'lucide-react'

const projects = [
  {
    index: '01',
    title: '织光女装集合店',
    en: 'A quiet retail sequence shaped by light, fabric and pause.',
    meta: 'Retail Interior / Guangzhou / 2025',
    image:
      'https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=2200&q=92',
    crop:
      'https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=1200&q=90',
    zh: '低照度光线被压进材料缝隙，动线不被说明，而是在观看、触碰、停留之间慢慢形成。',
  },
  {
    index: '02',
    title: '山谷办公会客厅',
    en: 'Workplace as a restrained room for conversation.',
    meta: 'Workplace / Shenzhen / 2024',
    image:
      'https://images.unsplash.com/photo-1497366811353-6870744d04b2?auto=format&fit=crop&w=2200&q=92',
    crop:
      'https://images.unsplash.com/photo-1518005020951-eccb494ad742?auto=format&fit=crop&w=1200&q=90',
    zh: '开放空间被重新压缩为一组可停留的界面，尺度、阴影和视线让办公回到人的身体经验。',
  },
  {
    index: '03',
    title: '静物材料展厅',
    en: 'A material archive where objects remain still.',
    meta: 'Showroom / Foshan / 2024',
    image:
      'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=2200&q=92',
    crop:
      'https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=90',
    zh: '墙面退后，产品安静前置。空间像一张低声的背景，让材质自己发出重量。',
  },
]

const copy = {
  zh: {
    language: 'CN',
    studioLine: '空间不是被装饰的界面，而是一段可被进入的叙事。',
    studioSub:
      '我们用光线、比例、阴影和材质建立品牌气质。中文作为空间的主声部，英文只保留国际语境里的低声注脚。',
    oneLine: '让空间在沉默中形成记忆。',
    methodTitle: '从一条线、一束光、一个转角开始。',
    methodBody:
      '再筑空间设计关注建筑摄影中的暗部、温度和阴影关系，也关注现场落地时不可回避的尺度、预算与工艺。',
    contactTitle: '把项目地址、面积、预算与开业时间发给我们。',
  },
  en: {
    language: 'EN',
    studioLine: 'Space is not a surface. It is a slow sequence of attention.',
    studioSub:
      'We build atmosphere through proportion, shadow, material and restraint. Chinese remains the primary voice; English acts as an editorial trace.',
    oneLine: 'A room becomes memorable when it knows when to be silent.',
    methodTitle: 'Begin with a line, a light condition, a turn.',
    methodBody:
      'Zai Zhu studies the temperature of shadow, the discipline of detail and the quiet presence of brands in physical space.',
    contactTitle: 'Send the site, scale, budget and opening schedule.',
  },
}

function App() {
  const [language, setLanguage] = useState('zh')
  const t = copy[language]

  useEffect(() => {
    const root = document.documentElement
    const updateScroll = () => {
      const y = window.scrollY
      root.style.setProperty('--scroll-y', `${y * 0.055}px`)
      root.style.setProperty('--scroll-x', `${y * 0.035}px`)
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) entry.target.classList.add('is-visible')
        })
      },
      { threshold: 0.16 },
    )

    document.querySelectorAll('.reveal').forEach((node) => observer.observe(node))
    updateScroll()
    window.addEventListener('scroll', updateScroll, { passive: true })

    return () => {
      window.removeEventListener('scroll', updateScroll)
      observer.disconnect()
    }
  }, [language])

  return (
    <main className="spatial-site" data-language={language}>
      <div className="grain" aria-hidden="true" />
      <div className="architectural-grid" aria-hidden="true" />

      <nav className="site-nav" aria-label="Main navigation">
        <a href="#top" className="wordmark" aria-label="再筑空间设计首页">
          <span>再筑空间设计</span>
          <small>ZAI ZHU SPACE DESIGN</small>
        </a>
        <div className="nav-links">
          <a href="#works">WORKS</a>
          <a href="#studio">STUDIO</a>
          <a href="#narrative">NARRATIVE</a>
          <a href="#contact">CONTACT</a>
        </div>
        <button
          className="language-switch"
          type="button"
          onClick={() => setLanguage((current) => (current === 'zh' ? 'en' : 'zh'))}
          aria-label="切换语言"
        >
          <span className={language === 'zh' ? 'active' : ''}>CN</span>
          <span>/</span>
          <span className={language === 'en' ? 'active' : ''}>EN</span>
        </button>
      </nav>

      <section className="hero-space" id="top" aria-label="再筑空间设计">
        <div className="hero-photo drift-photo">
          <img
            src="https://images.unsplash.com/photo-1600607688969-a5bfcd646154?auto=format&fit=crop&w=2400&q=94"
            alt=""
          />
        </div>
        <div className="hero-slice drift-photo delay-motion">
          <img
            src="https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=1600&q=92"
            alt=""
          />
        </div>
        <div className="hero-title reveal">
          <p>ARCHITECTURE / INTERIOR / ATMOSPHERE</p>
          <h1>
            再筑
            <br />
            空间设计
          </h1>
        </div>
        <div className="hero-line-text reveal delay-1">
          <span>空间摄影</span>
          <span>Spatial Cinema</span>
          <span>克制</span>
        </div>
      </section>

      <section className="void-section" id="studio">
        <div className="void-rule" aria-hidden="true" />
        <p className="section-code">STUDIO / 00</p>
        <h2 className="reveal">{t.studioLine}</h2>
        <p className="bilingual-note reveal delay-1">{t.studioSub}</p>
      </section>

      <section className="compressed-photo" id="narrative" aria-label="空间叙事">
        <div className="compressed-mask parallax-layer">
          <img
            src="https://images.unsplash.com/photo-1518005020951-eccb494ad742?auto=format&fit=crop&w=2000&q=92"
            alt="建筑局部摄影"
          />
        </div>
        <h2 className="reveal">{t.oneLine}</h2>
      </section>

      <section className="story-scroll" id="works" aria-label="Works">
        {projects.map((project, index) => (
          <article className="project-chapter" key={project.title}>
            <div className="chapter-number">{project.index}</div>
            <div className="chapter-image parallax-layer">
              <img src={project.image} alt={`${project.title}空间摄影`} />
            </div>
            <div className="chapter-crop drift-photo">
              <img src={project.crop} alt="" />
            </div>
            <div className="chapter-text reveal">
              <p>{project.meta}</p>
              <h2>{project.title}</h2>
              <small>{project.en}</small>
              <em>{language === 'zh' ? project.zh : project.en}</em>
            </div>
            {index === 1 && <div className="spatial-gap" aria-hidden="true" />}
          </article>
        ))}
      </section>

      <section className="line-method">
        <div className="method-ruler" aria-hidden="true" />
        <p className="section-code">METHOD / 04</p>
        <h2 className="reveal">{t.methodTitle}</h2>
        <p className="bilingual-note reveal delay-1">{t.methodBody}</p>
        <div className="method-terms reveal delay-2">
          <span>Light</span>
          <span>Material</span>
          <span>Shadow</span>
          <span>Silence</span>
        </div>
      </section>

      <section className="contact-space" id="contact">
        <div className="contact-title reveal">
          <p>CONTACT / GUANGZHOU</p>
          <h2>{t.contactTitle}</h2>
        </div>
        <address className="contact-lines reveal delay-1">
          <a href="mailto:864965964@qq.com">
            <Mail size={15} />
            864965964@qq.com
          </a>
          <a href="tel:+8613428800201">
            <Phone size={15} />
            +86 13428800201
          </a>
          <span>
            <MapPin size={15} />
            广东省广州市荔湾区西增路63号D6A-F08
          </span>
        </address>
        <a className="contact-link reveal delay-2" href="mailto:864965964@qq.com">
          Begin a conversation
          <ArrowUpRight size={15} />
        </a>
      </section>
    </main>
  )
}

export default App
