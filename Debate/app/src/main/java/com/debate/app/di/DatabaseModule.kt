package com.debate.app.di

import android.content.Context
import com.debate.app.data.local.dao.DebateDao
import com.debate.app.data.local.dao.JudgeDao
import com.debate.app.data.local.dao.ReferenceDao
import com.debate.app.data.local.database.AppDatabase
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideCoroutineScope(): CoroutineScope {
        return CoroutineScope(SupervisorJob() + Dispatchers.IO)
    }

    @Provides
    @Singleton
    fun provideDatabase(
        @ApplicationContext context: Context,
        scope: CoroutineScope
    ): AppDatabase {
        return AppDatabase.getDatabase(context, scope)
    }

    @Provides
    fun provideDebateDao(database: AppDatabase): DebateDao {
        return database.debateDao()
    }

    @Provides
    fun provideReferenceDao(database: AppDatabase): ReferenceDao {
        return database.referenceDao()
    }

    @Provides
    fun provideJudgeDao(database: AppDatabase): JudgeDao {
        return database.judgeDao()
    }
}
