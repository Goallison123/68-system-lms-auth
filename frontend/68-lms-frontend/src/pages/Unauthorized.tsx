
import { Link } from "react-router-dom";

export function Unauthorized() {
  return (
    <main className="relative flex min-h-screen w-full items-center justify-center overflow-hidden bg-gradient-to-br from-white-700 to-white-500 text-green-700">

      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {[
          ["top-[10%]", "left-[70%]", "1s"],
          ["top-[40%]", "left-[50%]", "2s"],
          ["top-[60%]", "left-[90%]", "3s"],
          ["top-[90%]", "left-[40%]", "0s"],
          ["top-[20%]", "left-[30%]", "0.5s"],
        ].map(([top, left, delay], i) => (
          <div
            key={i}
            className={`absolute ${top} ${left} h-1.5 w-1.5 rounded-full bg-white animate-pulse`}
            style={{ animationDelay: delay }}
          />
        ))}
      </div>

      {/* Moon */}
      <div className="absolute -left-[350px] -top-[180px] h-[900px] w-[900px] rounded-full bg-gradient-to-br from-green-300 to-green-500 shadow-[0_0_30px_rgba(0,0,0,0.5)]">
        <div className="absolute left-[500px] top-[250px] h-[180px] w-[60px] rounded-full bg-gradient-to-r from-green-400 to-green-600 opacity-60" />
        <div className="absolute left-[280px] top-[500px] h-[90px] w-[90px] rounded-full bg-gradient-to-r from-green-400 to-green-600 opacity-50" />
        <div className="absolute left-[650px] top-[650px] h-[45px] w-[45px] rounded-full bg-gradient-to-r from-green-400 to-green-600 opacity-50" />
      </div>

      {/* Error Content */}
      <section className="relative z-10 w-full max-w-7xl px-8 py-20 md:px-16">
        <div className="max-w-lg text-[#363e49]">
          <p className="mb-2 text-sm font-bold uppercase tracking-[0.3em] text-white/50">
            Access Restricted
          </p>

          <h1 className="text-8xl font-black leading-none tracking-tighter sm:text-[10rem]">
            401
          </h1>

          <h2 className="mt-4 text-3xl font-bold sm:text-4xl">
            Unauthorized
          </h2>

          <p className="mt-4 max-w-sm text-base leading-relaxed text-[#363e49]/70">
            Looks like you don't have permission to access this area.
            You may need to sign in or request access from an administrator.
          </p>

          <div className="mt-10 flex flex-wrap gap-3">
            <Link
              to="/"
              className="rounded-full border-2 border-green-400 bg-white px-8 py-3 text-sm font-bold tracking-wider text-green-700 transition-all hover:bg-transparent hover:text-[#363e49]"
            >
              RETURN TO DASHBOARD
            </Link>

            <a
              href="mailto:support@68system.com"
              className="rounded-full border-2 border-green-400 px-8 py-3 text-sm font-bold tracking-wider text-green-700 transition-all hover:bg-green-400 hover:text-white"
            >
              CONTACT
            </a>
          </div>
        </div>
      </section>


      <div className="pointer-events-none absolute left-[65%] top-[52%] hidden h-[300px] w-[185px] -translate-x-1/2 -translate-y-1/2 rotate-12 animate-[float_5s_ease-in-out_infinite] lg:block">


        <div className="absolute left-[47px] top-[90px] h-[90px] w-[86px] rounded-lg bg-[#bfbfbf]" />


        <div className="absolute left-[55px] top-[115px] h-[80px] w-[70px] rounded-lg bg-[#e6e6e6]" />

        <div className="absolute left-[68px] top-[140px] h-[25px] w-[45px] rounded-md bg-[#d9d9d9]" />


        <div className="absolute left-[9px] top-[127px] h-5 w-[65px] -rotate-[30deg] rounded-lg bg-[#e6e6e6]" />
        <div className="absolute left-[7px] top-[102px] h-[45px] w-5 -rotate-12 rounded-full bg-[#e6e6e6]" />

        <div className="absolute left-[100px] top-[113px] h-5 w-[65px] -rotate-12 rounded-lg bg-[#e6e6e6]" />
        <div className="absolute left-[141px] top-[78px] h-[45px] w-5 -rotate-12 rounded-full bg-[#e6e6e6]" />


        <div className="absolute left-[6px] top-[122px] h-1 w-[21px] -rotate-[15deg] rounded-full bg-green-400" />
        <div className="absolute left-[141px] top-[98px] h-1 w-[21px] -rotate-12 rounded-full bg-green-400" />


        <div className="absolute left-[50px] top-[188px] h-[75px] w-[23px] rotate-[10deg] bg-[#e6e6e6]" />
        <div className="absolute left-[108px] top-[188px] h-[75px] w-[23px] -rotate-[10deg] bg-[#e6e6e6]" />

        <div className="absolute left-[43px] top-[240px] h-5 w-7 rotate-[10deg] rounded-t-full border-b-4 border-green-400 bg-white" />
        <div className="absolute left-[111px] top-[240px] h-5 w-7 -rotate-[10deg] rounded-t-full border-b-4 border-green-400 bg-white" />

        <div className="absolute left-[60px] top-[60px] flex h-[60px] w-[60px] items-center justify-center rounded-[2rem] bg-white">
          <div className="relative h-[43px] w-[48px] rounded-[40%] border-2 border-white bg-[#2f3640]">
            <div className="absolute left-2 top-2 h-2 w-5 rotate-[-25deg] rounded-full bg-white/30" />
            <div className="absolute bottom-2 right-2 h-1.5 w-1.5 rounded-full bg-white/30" />
          </div>
        </div>
      </div>

      <div className="absolute bottom-6 left-0 right-0 z-10 text-center text-xs tracking-widest text-white/30">
        401 · UNAUTHORIZED ACCESS
      </div>
    </main>
  );
}
