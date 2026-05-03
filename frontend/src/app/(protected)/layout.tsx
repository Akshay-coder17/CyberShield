'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Navbar from '@/src/components/Navbar'
import { useAuth } from '@/src/hooks/useAuth'

export default function ProtectedLayout({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth()
  const currentUser = user as { onboarding_done?: boolean } | null
  const router = useRouter()

  useEffect(() => {
    if (loading) return
    if (!currentUser) {
      router.push('/auth')
      return
    }
    if (!currentUser.onboarding_done) {
      router.push('/onboarding')
    }
  }, [loading, currentUser, router])

  if (loading || !currentUser || !currentUser.onboarding_done) {
    return (
      <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#6F6F6F' }}>
        Loading...
      </div>
    )
  }

  return (
    <>
      <Navbar />
      {children}
    </>
  )
}
