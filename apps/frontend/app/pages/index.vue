<script setup lang="ts">
const goToLogin = () => {
  navigateTo('/login')
}
</script>

<template>
  <div class="min-h-screen bg-[#191919] text-[#191919]">
    <!-- Navbar -->
    <header class="border-b border-black/10 bg-white/90 backdrop-blur">
      <div class="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
        <div class="flex items-center gap-2">
          <div class="flex h-7 w-7 items-center justify-center rounded-full bg-black text-sm font-bold text-white">
            M
          </div>
          <span class="text-sm font-semibold tracking-tight">
            MEDD
          </span>
        </div>
        <nav class="hidden items-center gap-6 text-xs text-black/70 md:flex">
          <a href="#about" class="hover:text-black">About</a>
          <a href="#services" class="hover:text-black">Services</a>
          <a href="#process" class="hover:text-black">Process</a>
          <a href="#team" class="hover:text-black">Team</a>
        </nav>
        <button
          type="button"
          class="rounded-full border border-black px-4 py-1.5 text-xs font-semibold hover:bg-black hover:text-white"
          @click="goToLogin"
        >
          Go to app
        </button>
      </div>
    </header>

    <main class="bg-[#f5f5f5]">
      <!-- HERO -->
      <section class="border-b border-black/10 bg-white">
        <div class="mx-auto flex max-w-6xl flex-col gap-10 px-4 py-12 md:flex-row md:items-center">
          <div class="space-y-6 md:w-1/2">
            <h1 class="text-3xl font-semibold leading-tight tracking-tight md:text-4xl">
              Navigating your membership payments for success.
            </h1>
            <p class="text-sm text-black/70">
              MEDD helps you track participants, monthly fees and reminders in one modern interface.
              Import your data, follow payments and send WhatsApp reminders in a few clicks.
            </p>
            <div class="flex flex-col gap-3 text-xs md:flex-row md:items-center">
              <button
                type="button"
                class="inline-flex items-center justify-center rounded-full bg-black px-5 py-2 font-semibold text-white hover:bg-[#151515]"
                @click="goToLogin"
              >
                Sign in to MEDD
              </button>
              <span class="text-black/60">
                Or explore the dashboard once connected.
              </span>
            </div>
          </div>

          <!-- Illustration placeholder -->
          <div class="md:w-1/2">
            <div class="rounded-3xl border border-black/10 bg-[#f5f5f5] p-6">
              <p class="text-xs font-medium text-black/60">
                Quick overview
              </p>
              <div class="mt-4 grid gap-4 md:grid-cols-2">
                <div class="rounded-2xl bg-[#191919] p-4 text-white">
                  <p class="text-[11px] text-white/70">
                    Total payments
                  </p>
                  <p class="mt-2 text-xl font-semibold">
                    12 450 €
                  </p>
                  <p class="mt-1 text-[11px] text-lime-300">
                    +8% vs last year
                  </p>
                </div>
                <div class="rounded-2xl bg-[#CCFF00] p-4 text-sm">
                  <p class="text-[11px] font-medium">
                    Payment rate
                  </p>
                  <p class="mt-2 text-xl font-semibold">
                    87 %
                  </p>
                  <p class="mt-1 text-[11px] text-black/70">
                    20 members late
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- SERVICES -->
      <section
        id="services"
        class="border-b border-black/10 bg-[#f5f5f5]"
      >
        <div class="mx-auto max-w-6xl px-4 py-12 space-y-6">
          <div class="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
            <div class="space-y-2">
              <span class="inline-block rounded-md bg-[#CCFF00] px-3 py-1 text-xs font-semibold">
                Services
              </span>
              <p class="text-sm text-black/70">
                MEDD centralises everything you need to manage participants and their fees.
              </p>
            </div>
          </div>

          <div class="grid gap-4 md:grid-cols-2">
            <div class="rounded-3xl bg-white dark:bg-gray-800 p-5 shadow-sm">
              <p class="inline-block rounded-md bg-[#CCFF00] px-2 py-1 text-xs font-semibold">
                Participants
              </p>
              <p class="mt-3 text-sm font-semibold text-gray-900 dark:text-gray-100">
                Full participant management
              </p>
              <p class="mt-1 text-xs text-black/70 dark:text-gray-400">
                Create, edit and remove participants with their contact details, terrains and stats.
              </p>
            </div>
            <div class="rounded-3xl bg-[#CCFF00] p-5 shadow-sm">
              <p class="inline-block rounded-md bg-white px-2 py-1 text-xs font-semibold">
                Cotisations
              </p>
              <p class="mt-3 text-sm font-semibold">
                Monthly fee tracking
              </p>
              <p class="mt-1 text-xs text-black/80">
                Record payments month by month, visualise unpaid amounts and export reports.
              </p>
            </div>
            <div class="rounded-3xl bg-white dark:bg-gray-800 p-5 shadow-sm">
              <p class="inline-block rounded-md bg-black px-2 py-1 text-xs font-semibold text-white">
                Relances
              </p>
              <p class="mt-3 text-sm font-semibold text-gray-900 dark:text-gray-100">
                WhatsApp reminders
              </p>
              <p class="mt-1 text-xs text-black/70 dark:text-gray-400">
                Generate pre-filled WhatsApp messages for each late participant.
              </p>
            </div>
            <div class="rounded-3xl bg-white dark:bg-gray-800 p-5 shadow-sm">
              <p class="inline-block rounded-md bg-black px-2 py-1 text-xs font-semibold text-white">
                Import / Export
              </p>
              <p class="mt-3 text-sm font-semibold text-gray-900 dark:text-gray-100">
                Excel integration
              </p>
              <p class="mt-1 text-xs text-black/70 dark:text-gray-400">
                Import your historical data from Excel and export up-to-date overviews in one click.
              </p>
            </div>
          </div>
        </div>
      </section>

      <!-- CTA -->
      <section class="border-b border-black/10 bg-white">
        <div class="mx-auto max-w-6xl px-4 py-8">
          <div class="flex flex-col items-start gap-6 rounded-3xl bg-[#f5f5f5] px-6 py-6 md:flex-row md:items-center md:justify-between">
            <div class="space-y-2">
              <h2 class="text-lg font-semibold">
                Let’s make things happen.
              </h2>
              <p class="text-xs text-black/70">
                Connect your backend and start managing your participants and cotisations with a clear,
                modern interface.
              </p>
            </div>
            <button
              type="button"
              class="rounded-full bg-black px-5 py-2 text-xs font-semibold text-white hover:bg-[#151515]"
              @click="goToLogin"
            >
              Go to login
            </button>
          </div>
        </div>
      </section>
    </main>

    <footer class="border-t border-black/10 bg-[#191919] text-[11px] text-white/70">
      <div class="mx-auto flex max-w-6xl flex-col items-center justify-between gap-2 px-4 py-4 md:flex-row">
        <span>MEDD · Membership & Cotisations</span>
        <span>Frontend Nuxt · Backend FastAPI</span>
      </div>
    </footer>
  </div>
</template>

