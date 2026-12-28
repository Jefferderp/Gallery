package org.fossify.gallery

import android.app.Activity
import android.app.Application
import android.os.Bundle
import com.github.ajalt.reprint.core.Reprint
import com.squareup.picasso.Downloader
import com.squareup.picasso.Picasso
import okhttp3.Request
import okhttp3.Response
import org.fossify.commons.FossifyApp

class App : FossifyApp() {

    override val isAppLockFeatureAvailable = true

    override fun onCreate() {
        super.onCreate()
        registerActivityLifecycleCallbacks(GalleryForeground)
        Reprint.initialize(this)
        Picasso.setSingletonInstance(Picasso.Builder(this).downloader(object : Downloader {
            override fun load(request: Request) = Response.Builder().build()

            override fun shutdown() {}
        }).build())
    }
}

// Count visible activities rather than using a delayed process lifecycle event:
// a quick round trip through Recents must count, but opening a photo must not.
internal object GalleryForeground : Application.ActivityLifecycleCallbacks {
    private var started = 0
    private var changingConfiguration = false
    var refreshPending = true
        private set

    override fun onActivityStarted(activity: Activity) {
        if (started++ == 0 && !changingConfiguration) {
            refreshPending = true
        }
    }

    override fun onActivityStopped(activity: Activity) {
        started--
        changingConfiguration = activity.isChangingConfigurations
    }

    // Only consume after permissions and any folder lock have been handled.
    fun consumeRefresh(): Boolean = refreshPending.also { refreshPending = false }

    override fun onActivityCreated(activity: Activity, state: Bundle?) = Unit
    override fun onActivityResumed(activity: Activity) = Unit
    override fun onActivityPaused(activity: Activity) = Unit
    override fun onActivitySaveInstanceState(activity: Activity, state: Bundle) = Unit
    override fun onActivityDestroyed(activity: Activity) = Unit
}
