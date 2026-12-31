import java.util.Properties

plugins {
  alias(libs.plugins.android.application)
  alias(libs.plugins.compose.compiler)
  alias(libs.plugins.kotlin.serialization)
}

val keystorePropsFile = rootProject.file("keystore.properties")
val keystoreProps = Properties()
if (keystorePropsFile.exists()) {
  keystorePropsFile.inputStream().use { keystoreProps.load(it) }
}

val envKeystorePath = System.getenv("KA_KEYSTORE_PATH") ?: keystoreProps.getProperty("storeFile")
val envKeystorePass = System.getenv("KA_KEYSTORE_PASSWORD") ?: keystoreProps.getProperty("storePassword")
val envKeyAlias = System.getenv("KA_KEY_ALIAS") ?: keystoreProps.getProperty("keyAlias")
val envKeyPass = System.getenv("KA_KEY_PASSWORD") ?: keystoreProps.getProperty("keyPassword")
val keystoreFile = if (!envKeystorePath.isNullOrBlank()) {
  if (file(envKeystorePath).exists()) file(envKeystorePath) else rootProject.file(envKeystorePath)
} else null
val hasCustomSigning = keystoreFile != null &&
  !envKeystorePass.isNullOrBlank() &&
  !envKeyAlias.isNullOrBlank() &&
  !envKeyPass.isNullOrBlank() &&
  keystoreFile.exists()

android {
  namespace = "com.knowledgeauction.app"
  compileSdk = 36
  defaultConfig {
    applicationId = "com.knowledgeauction.app"
    minSdk = 24
    targetSdk = 36
    versionCode = 3
    versionName = "2.1.0"
  }

  signingConfigs {
    if (hasCustomSigning) {
      create("release") {
        storeFile = keystoreFile!!
        storePassword = envKeystorePass
        keyAlias = envKeyAlias
        keyPassword = envKeyPass
      }
    }
  }

  buildTypes {
    release {
      isMinifyEnabled = true
      isShrinkResources = true
      proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
      signingConfig = if (hasCustomSigning) {
        signingConfigs.getByName("release")
      } else {
        // Fallback test-signing so the minified release APK is installable on devices
        // when production signing credentials are not supplied.
        signingConfigs.getByName("debug")
      }
    }
  }

  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }
  buildFeatures {
    compose = true
    aidl = false
    buildConfig = false
    shaders = false
  }

  packaging {
    resources {
      excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
  }
  androidResources {
    noCompress += listOf("bin")
  }
}

kotlin {
  jvmToolchain(17)
}

dependencies {
  val composeBom = platform(libs.androidx.compose.bom)
  implementation(composeBom)
  androidTestImplementation(composeBom)

  implementation(libs.androidx.core.ktx)
  implementation(libs.androidx.lifecycle.runtime.ktx)
  implementation(libs.androidx.activity.compose)
  implementation(libs.androidx.lifecycle.runtime.compose)
  implementation(libs.androidx.lifecycle.viewmodel.compose)
  implementation(libs.androidx.compose.ui)
  implementation(libs.androidx.compose.ui.tooling.preview)
  implementation(libs.androidx.compose.material3)
  debugImplementation(libs.androidx.compose.ui.tooling)
  androidTestImplementation(libs.androidx.compose.ui.test.junit4)
  debugImplementation(libs.androidx.compose.ui.test.manifest)

  testImplementation(libs.junit)
  testImplementation(libs.kotlinx.coroutines.test)
  androidTestImplementation(libs.androidx.test.core)
  androidTestImplementation(libs.androidx.test.ext.junit)
  androidTestImplementation(libs.androidx.test.runner)
  androidTestImplementation(libs.androidx.test.espresso.core)
  implementation(libs.androidx.navigation3.ui)
  implementation(libs.androidx.navigation3.runtime)
  implementation(libs.androidx.lifecycle.viewmodel.navigation3)
}
