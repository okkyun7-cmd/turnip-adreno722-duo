/* Turnip Duo PGO training writer, linked into the -pgo-train driver only.
 *
 * A -fprofile-generate build keeps its counters in memory and would write them
 * to default.profraw in the working directory at exit, which on Android is
 * neither writable nor reached when an app is killed. This sets a file in the
 * app's own folder on shared storage, <storage>/Android/data/<package>/files/
 * turnip-pgo/, one file per process (time and pid in the name), and writes the
 * current counts there every 15 seconds from a thread of its own, so killing
 * the app loses at most the last 15 seconds. Each write replaces the file with
 * the totals so far. The folder is the app's own, so no storage permission is
 * needed, and USB file transfer can copy it.
 */
#include <android/log.h>
#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

int __llvm_profile_write_file(void);
void __llvm_profile_set_filename(const char *name);

#define TAG "TurnipDuoPGO"
#define PERIOD_S 15

static char pgo_path[512];

static void *
pgo_writer(void *arg)
{
   (void)arg;
   int written = 0;
   for (;;) {
      sleep(PERIOD_S);
      if (__llvm_profile_write_file() == 0) {
         if (!written++)
            __android_log_print(ANDROID_LOG_INFO, TAG, "writing counts to %s every %d s",
                                pgo_path, PERIOD_S);
      } else {
         __android_log_print(ANDROID_LOG_WARN, TAG, "could not write %s", pgo_path);
      }
   }
   return NULL;
}

__attribute__((constructor)) static void
pgo_writer_start(void)
{
   char pkg[256] = {0};
   FILE *f = fopen("/proc/self/cmdline", "re");
   if (f) {
      size_t n = fread(pkg, 1, sizeof(pkg) - 1, f);
      pkg[n < sizeof(pkg) ? n : sizeof(pkg) - 1] = '\0';
      fclose(f);
   }
   /* "dev.app:game" -> "dev.app": the folder belongs to the package. */
   char *colon = strchr(pkg, ':');
   if (colon)
      *colon = '\0';
   if (!pkg[0] || strchr(pkg, '/')) {
      __android_log_print(ANDROID_LOG_WARN, TAG, "no package name, not recording");
      return;
   }

   static const char *roots[] = { "/storage/emulated/0", "/sdcard" };
   char dir[400];
   int ok = 0;
   for (unsigned i = 0; i < sizeof(roots) / sizeof(roots[0]) && !ok; i++) {
      snprintf(dir, sizeof(dir), "%s/Android/data/%s/files", roots[i], pkg);
      mkdir(dir, 0770);
      snprintf(dir, sizeof(dir), "%s/Android/data/%s/files/turnip-pgo", roots[i], pkg);
      if (mkdir(dir, 0770) == 0 || errno == EEXIST)
         ok = 1;
   }
   if (!ok) {
      __android_log_print(ANDROID_LOG_WARN, TAG, "cannot create %s: %s", dir, strerror(errno));
      return;
   }

   snprintf(pgo_path, sizeof(pgo_path), "%s/turnip-%ld-%d.profraw", dir,
            (long)time(NULL), (int)getpid());
   __llvm_profile_set_filename(pgo_path);

   pthread_t t;
   if (pthread_create(&t, NULL, pgo_writer, NULL) == 0)
      pthread_detach(t);
   __android_log_print(ANDROID_LOG_INFO, TAG, "recording to %s", pgo_path);
}
