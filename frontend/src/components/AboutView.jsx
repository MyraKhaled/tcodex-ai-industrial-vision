function AboutView() {
  return (
    <div className="about-card">
      <div className="about-header">
        <img src="/logo.jpg" alt="TCodex logo" className="about-logo-img" />
        <div className="about-header-text">
          <div className="company">TCodex — TeachCode X</div>
          <div className="tagline">Ariana Centre, Office A206 &middot; IT Services &amp; Consulting</div>
        </div>
      </div>

      <section className="about-section">
        <h4>About TCodex</h4>
        <p>
          TCodex — also known as TeachCode X — is an accelerated training center as well
          as an IT services and technology consulting company based in Tunisia, with a
          presence in Ariana. The team designs tailored, innovative solutions aimed at
          driving growth and operational efficiency, working closely with clients to
          streamline and modernize their technology processes. Internally, TCodex places
          a strong emphasis on innovation, continuous learning, and teamwork — values
          reflected in how interns are mentored and integrated into real project work
          rather than kept on the sidelines.
        </p>
      </section>

      <div className="about-divider" />

      <section className="about-section">
        <h4>Contact</h4>
        <div className="contact-list">
          <div className="contact-row">
            <span className="contact-label">Address</span>
            <span className="contact-value">Ariana Centre, Bureau A206, 2080 Ariana, Tunisia</span>
          </div>
          <div className="contact-row">
            <span className="contact-label">Phone</span>
            <span className="contact-value">+216 96 821 654</span>
          </div>
          <div className="contact-row">
            <span className="contact-label">LinkedIn</span>
            <a
              className="contact-link"
              href="https://www.linkedin.com/company/teachcode-%D8%A8%D8%A7%D9%84%D8%AA%D9%88%D9%86%D8%B3%D9%8A/"
              target="_blank"
              rel="noreferrer"
            >
              TCodeX (TeachCode X)
            </a>
          </div>
        </div>
      </section>
    </div>
  )
}

export default AboutView