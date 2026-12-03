import groovy.json.JsonSlurper

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// One APK per style in config/styles.json (each is its own icon pack in Lawnchair).
@Suppress("UNCHECKED_CAST")
val styles = (JsonSlurper().parse(rootProject.file("config/styles.json")) as Map<String, Any>)["styles"]
        as Map<String, Map<String, Any>>

android {
    namespace = "com.androtheme"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.androtheme"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"
    }

    flavorDimensions += "style"
    productFlavors {
        styles.keys.forEach { key ->
            create(key) {
                dimension = "style"
                applicationIdSuffix = ".$key"
            }
        }
    }

    // Fixed key so new builds install over old ones without uninstalling.
    signingConfigs {
        create("shared") {
            storeFile = file("debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    buildTypes {
        getByName("debug") { signingConfig = signingConfigs.getByName("shared") }
        getByName("release") {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("shared")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
