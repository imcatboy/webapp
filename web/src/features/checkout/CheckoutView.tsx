import styles from './CheckoutView.module.scss'

interface CheckoutViewProps {
  fullName: string
  address: string
  submitting: boolean
  onFullNameChange: (value: string) => void
  onAddressChange: (value: string) => void
  onSubmit: () => void
}

export function CheckoutView({
  fullName,
  address,
  submitting,
  onFullNameChange,
  onAddressChange,
  onSubmit,
}: CheckoutViewProps) {
  return (
    <section className={styles.section}>
      <h2>Оформление</h2>

      <div className={styles.form}>
        <label className={styles.label}>
          <span>ФИО</span>
          <input
            className={styles.input}
            type="text"
            value={fullName}
            onChange={(event) => onFullNameChange(event.target.value)}
          />
        </label>
        <label className={styles.label}>
          <span>Адрес</span>
          <textarea
            className={styles.textarea}
            value={address}
            onChange={(event) => onAddressChange(event.target.value)}
          />
        </label>
      </div>

      <footer className={styles.footer}>
        <button type="button" onClick={onSubmit} disabled={submitting || !fullName.trim() || !address.trim()}>
          Подтвердить
        </button>
      </footer>
    </section>
  )
}
