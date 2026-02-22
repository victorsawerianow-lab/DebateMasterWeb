package com.debate.app.di

import com.debate.app.data.repository.DebateRepository
import com.debate.app.data.repository.DebateRepositoryImpl
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {

    @Binds
    @Singleton
    abstract fun bindDebateRepository(
        debateRepositoryImpl: DebateRepositoryImpl
    ): DebateRepository
}
